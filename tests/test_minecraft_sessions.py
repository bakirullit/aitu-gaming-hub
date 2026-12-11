"""Play-session tracking: heartbeat fallback, push events, server lifecycle, monitor."""
import asyncio
import json
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy import select
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from common.config import settings
from common.database.base import Base
from common.enums import UserRole
from common.models.minecraft import MinecraftServer, MinecraftWhitelist
from common.models.minecraft_stats import (
    MinecraftBackup,
    MinecraftNotificationPrefs,
    MinecraftPlaySession,
    MinecraftServerMetric,
)
from common.models.user import User
from main import app
from services import mc_cache, minecraft_notify
from services.minecraft_monitor import run_monitor_tick
from services.minecraft_stats_service import get_stopping_reason, is_push_mode
from web.api.dependencies import get_db_session

SECRET = "mc_events_test_secret"
AUTH = {"Authorization": f"Bearer {SECRET}"}
SERVER = "northgrid-vanilla"
STEVE_UUID = "00000000-0000-0000-0000-00000000000a"
ALEX_UUID = "00000000-0000-0000-0000-00000000000b"


@pytest.fixture
async def db(monkeypatch):
    monkeypatch.setattr(settings, "MC_SERVER_API_SECRET", SECRET)
    monkeypatch.setattr(mc_cache, "_redis", lambda: None)
    mc_cache._fallback_cache.clear()

    engine = create_async_engine("sqlite+aiosqlite:///:memory:", echo=False)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    factory = async_sessionmaker(engine, expire_on_commit=False)

    async def override_get_db_session():
        async with factory() as session:
            yield session

    app.dependency_overrides[get_db_session] = override_get_db_session
    async with factory() as session:
        session.add_all([
            User(telegram_id=111, username="steve", role=UserRole.STUDENT, minecraft_nickname="SteveCraft"),
            User(telegram_id=222, username="alex", role=UserRole.STUDENT, minecraft_nickname="AlexPro"),
            MinecraftWhitelist(user_id=111, nickname="SteveCraft", is_active=True),
            MinecraftWhitelist(user_id=222, nickname="AlexPro", is_active=True),
            # Alex turned restart notifications off
            MinecraftNotificationPrefs(user_id=222, friend_online=False, server_restart=False),
        ])
        await session.commit()

    yield factory

    app.dependency_overrides.clear()
    mc_cache._fallback_cache.clear()
    await engine.dispose()


@pytest.fixture
def bot(monkeypatch):
    from core.lifespan import runtime

    fake = SimpleNamespace(send_message=AsyncMock())
    monkeypatch.setattr(runtime, "bot", fake)
    monkeypatch.setattr(minecraft_notify, "SEND_DELAY_SEC", 0)
    return fake


async def _drain_notifications() -> None:
    if minecraft_notify._background_tasks:
        await asyncio.gather(*list(minecraft_notify._background_tasks))


def _client() -> AsyncClient:
    return AsyncClient(transport=ASGITransport(app=app), base_url="http://test")


async def _register(ac: AsyncClient) -> None:
    res = await ac.post(
        "/api/server/register",
        json={"server_id": SERVER, "server_name": "NorthGrid Vanilla+", "public_address": "vanilla.y-not-devs.com"},
        headers=AUTH,
    )
    assert res.status_code == 200


async def _heartbeat(ac: AsyncClient, players: list[tuple[str, str]], **extra) -> None:
    res = await ac.post(
        "/api/server/heartbeat",
        json={
            "server_id": SERVER,
            "online_count": len(players),
            "players": [{"uuid": u, "name": n} for u, n in players],
            **extra,
        },
        headers=AUTH,
    )
    assert res.status_code == 200


async def _sessions(factory) -> list[MinecraftPlaySession]:
    async with factory() as session:
        stmt = select(MinecraftPlaySession).order_by(MinecraftPlaySession.id)
        return list((await session.execute(stmt)).scalars().all())


@pytest.mark.asyncio
async def test_heartbeat_mode_opens_and_closes_sessions(db):
    async with _client() as ac:
        await _register(ac)
        await _heartbeat(ac, [(STEVE_UUID, "SteveCraft")])
        await _heartbeat(ac, [(STEVE_UUID, "SteveCraft"), (ALEX_UUID, "AlexPro")])
        await _heartbeat(ac, [(ALEX_UUID, "AlexPro")])

    rows = await _sessions(db)
    assert len(rows) == 2
    steve, alex = rows
    assert steve.user_id == 111 and alex.user_id == 222
    assert steve.source == "heartbeat"
    assert steve.ended_at is not None and steve.end_reason == "quit" and steve.duration_sec >= 0
    assert alex.ended_at is None
    assert not await is_push_mode(SERVER)


@pytest.mark.asyncio
async def test_push_events_take_over_from_heartbeat(db):
    async with _client() as ac:
        await _register(ac)
        res = await ac.post(
            "/api/server/events",
            json={"event": "player_join", "server_id": SERVER, "player": {"uuid": STEVE_UUID, "name": "SteveCraft"}},
            headers=AUTH,
        )
        assert res.status_code == 200
        assert await is_push_mode(SERVER)

        # In push mode an empty heartbeat must not close the session.
        await _heartbeat(ac, [])
        assert (await _sessions(db))[0].ended_at is None

        # Duplicate join (plugin reload) replaces the session instead of stacking two.
        await ac.post(
            "/api/server/events",
            json={"event": "player_join", "server_id": SERVER, "player": {"uuid": STEVE_UUID, "name": "SteveCraft"}},
            headers=AUTH,
        )
        res = await ac.post(
            "/api/server/events",
            json={"event": "player_quit", "server_id": SERVER, "player": {"uuid": STEVE_UUID}},
            headers=AUTH,
        )
        assert res.json()["closed_sessions"] == 1

    rows = await _sessions(db)
    assert [r.end_reason for r in rows] == ["rejoin", "quit"]
    assert all(r.source == "event" and r.user_id == 111 for r in rows)


@pytest.mark.asyncio
async def test_heartbeat_gap_closes_sessions_at_last_heartbeat(db):
    async with _client() as ac:
        await _register(ac)
        await _heartbeat(ac, [(STEVE_UUID, "SteveCraft")])

        # Pretend Steve joined 15 min ago and the server went silent 10 min ago.
        last_seen = datetime.now(timezone.utc) - timedelta(minutes=10)
        async with db() as session:
            srv = (await session.execute(select(MinecraftServer))).scalar_one()
            srv.last_seen_at = last_seen
            play = (await session.execute(select(MinecraftPlaySession))).scalar_one()
            play.started_at = last_seen - timedelta(minutes=5)
            await session.commit()

        await _heartbeat(ac, [(STEVE_UUID, "SteveCraft")])

    old, new = await _sessions(db)
    assert old.end_reason == "heartbeat_gap"
    assert abs((old.ended_at.replace(tzinfo=timezone.utc) - last_seen).total_seconds()) < 1
    assert new.ended_at is None


@pytest.mark.asyncio
async def test_server_stopping_and_started_lifecycle(db, bot):
    async with _client() as ac:
        await _register(ac)
        await _heartbeat(ac, [(STEVE_UUID, "SteveCraft"), (ALEX_UUID, "AlexPro")])

        res = await ac.post(
            "/api/server/events",
            json={"event": "server_stopping", "server_id": SERVER, "reason": "restart", "grace_period_sec": 120},
            headers=AUTH,
        )
        assert res.status_code == 200
        assert res.json()["closed_sessions"] == 2
        assert await get_stopping_reason(SERVER) == "restart"
        await _drain_notifications()

        # Steve is subscribed by default, Alex opted out.
        assert bot.send_message.await_count == 1
        call = bot.send_message.await_args
        assert call.kwargs["chat_id"] == 111
        assert "перезапускается" in call.kwargs["text"] and "2 мин" in call.kwargs["text"]

        # A repeated stopping event does not spam players again.
        await ac.post("/api/server/events", json={"event": "server_stopping", "server_id": SERVER}, headers=AUTH)
        await _drain_notifications()
        assert bot.send_message.await_count == 1

        res = await ac.post("/api/server/events", json={"event": "server_started", "server_id": SERVER}, headers=AUTH)
        assert res.status_code == 200
        assert await get_stopping_reason(SERVER) is None
        await _drain_notifications()
        assert bot.send_message.await_count == 2
        assert "снова онлайн" in bot.send_message.await_args.kwargs["text"]
        assert "vanilla.y-not-devs.com" in bot.send_message.await_args.kwargs["text"]

    assert all(r.end_reason == "server_stopping" for r in await _sessions(db))


@pytest.mark.asyncio
async def test_server_started_closes_leftover_sessions(db, bot):
    async with _client() as ac:
        await _register(ac)
        await ac.post(
            "/api/server/events",
            json={"event": "player_join", "server_id": SERVER, "player": {"uuid": STEVE_UUID, "name": "SteveCraft"}},
            headers=AUTH,
        )
        res = await ac.post("/api/server/events", json={"event": "server_started", "server_id": SERVER}, headers=AUTH)
        assert res.json()["closed_sessions"] == 1
        await _drain_notifications()

    assert (await _sessions(db))[0].end_reason == "server_started"


@pytest.mark.asyncio
async def test_backup_completed_is_stored(db):
    async with _client() as ac:
        res = await ac.post(
            "/api/server/events",
            json={"event": "backup_completed", "server_id": SERVER, "status": "success", "size_mb": 1834.6, "message": "world.tar.zst"},
            headers=AUTH,
        )
        assert res.status_code == 200
        await ac.post(
            "/api/server/events",
            json={"event": "backup_completed", "server_id": SERVER, "status": "failed", "message": "No space left"},
            headers=AUTH,
        )

    async with db() as session:
        rows = (await session.execute(select(MinecraftBackup).order_by(MinecraftBackup.id))).scalars().all()
    assert [(r.status, r.size_mb) for r in rows] == [("success", 1834.6), ("failed", None)]


@pytest.mark.asyncio
async def test_events_validation_and_auth(db):
    async with _client() as ac:
        res = await ac.post("/api/server/events", json={"event": "server_started", "server_id": SERVER})
        assert res.status_code == 401
        res = await ac.post("/api/server/events", json={"event": "player_join", "server_id": SERVER}, headers=AUTH)
        assert res.status_code == 422
        res = await ac.post("/api/server/events", json={"event": "teleport", "server_id": SERVER}, headers=AUTH)
        assert res.status_code == 422


@pytest.mark.asyncio
async def test_event_timestamp_bounds(db):
    past = datetime.now(timezone.utc) - timedelta(minutes=5)
    future = datetime.now(timezone.utc) + timedelta(days=1)
    async with _client() as ac:
        await ac.post(
            "/api/server/events",
            json={"event": "player_join", "server_id": SERVER, "timestamp": past.isoformat(), "player": {"uuid": STEVE_UUID}},
            headers=AUTH,
        )
        await ac.post(
            "/api/server/events",
            json={"event": "player_join", "server_id": SERVER, "timestamp": future.isoformat(), "player": {"uuid": ALEX_UUID}},
            headers=AUTH,
        )

    steve, alex = await _sessions(db)
    assert abs((steve.started_at.replace(tzinfo=timezone.utc) - past).total_seconds()) < 1
    assert alex.started_at.replace(tzinfo=timezone.utc) < future - timedelta(hours=23)


@pytest.mark.asyncio
async def test_monitor_tick_records_metrics_and_closes_stale(db):
    now = datetime.now(timezone.utc)
    async with db() as session:
        session.add_all([
            MinecraftServer(server_id="live-srv", name="Live", public_address="a", game_host="h", last_seen_at=now),
            MinecraftServer(server_id="dead-srv", name="Dead", public_address="b", game_host="h",
                            last_seen_at=now - timedelta(minutes=10)),
            MinecraftPlaySession(server_id="dead-srv", player_uuid=STEVE_UUID, started_at=now - timedelta(minutes=30)),
            MinecraftPlaySession(server_id="live-srv", player_uuid=ALEX_UUID, started_at=now - timedelta(minutes=5)),
            MinecraftServerMetric(server_id="live-srv", created_at=now - timedelta(days=8), online_count=3, max_players=50),
        ])
        await session.commit()
    await mc_cache.cache_set(
        "mc:server:live-srv:live",
        json.dumps({"tps": 19.5, "mspt": 21.0, "online_count": 1, "max_players": 50}),
        ex=45,
    )

    await run_monitor_tick(db, tick=0)

    async with db() as session:
        sessions = {s.server_id: s for s in (await session.execute(select(MinecraftPlaySession))).scalars().all()}
        metrics = (await session.execute(select(MinecraftServerMetric))).scalars().all()

    assert sessions["dead-srv"].end_reason == "startup_cleanup"
    assert sessions["dead-srv"].duration_sec == 20 * 60
    assert sessions["live-srv"].ended_at is None

    by_server = {m.server_id: m for m in metrics}
    assert len(metrics) == 2  # 8-day-old point pruned, one fresh point per server
    assert by_server["live-srv"].tps == 19.5 and by_server["live-srv"].online_count == 1
    assert by_server["dead-srv"].tps is None and by_server["dead-srv"].online_count == 0
