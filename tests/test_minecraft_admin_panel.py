"""Stage 4: admin player card, kick / message, monitoring charts, alerts and expired temp bans."""
import json
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
from unittest.mock import AsyncMock, patch

import jwt
import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy import select
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from common.config import settings
from common.database.base import Base
from common.models.audit import AuditLog
from common.models.minecraft import MinecraftServer, MinecraftServerAccess
from common.models.minecraft_stats import MinecraftBackup, MinecraftPlaySession, MinecraftServerMetric
from common.models.user import User
from core.lifespan import runtime
from main import app
from services import mc_cache
from services.audit_service import log_audit_event
from services.minecraft_admin_service import mask_ip, mask_ips_in_text, release_expired_bans
from services.minecraft_alerts import run_alert_checks
from services.minecraft_stats_service import set_stopping
from web.api.dependencies import get_db_session

NOW = datetime.now(timezone.utc).replace(microsecond=0)
HEAD, DISC, SMM, PLAYER = 1, 2, 3, 42
ADMIN_CHAT = -100777


def _auth(telegram_id: int) -> dict:
    token = jwt.encode(
        {"sub": str(telegram_id), "exp": datetime.now(timezone.utc) + timedelta(hours=1)},
        settings.JWT_SECRET,
        algorithm="HS256",
    )
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
async def factory(monkeypatch):
    monkeypatch.setattr(mc_cache, "_redis", lambda: None)
    mc_cache._fallback_cache.clear()
    engine = create_async_engine("sqlite+aiosqlite:///:memory:", echo=False)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    f = async_sessionmaker(engine, expire_on_commit=False)

    async def override():
        async with f() as session:
            yield session

    app.dependency_overrides[get_db_session] = override
    async with f() as session:
        session.add_all([
            User(telegram_id=HEAD, username="head", role="head_admin", roles=["head_admin"], is_verified=True),
            User(telegram_id=DISC, username="disc", role="staff", roles=["discipline_admin"], is_verified=True),
            User(telegram_id=SMM, username="smm", role="staff", roles=["smm"], is_verified=True),
            User(telegram_id=PLAYER, username="steve", role="student", minecraft_nickname="Steve", is_whitelisted=True),
        ])
        await session.commit()
    yield f
    app.dependency_overrides.clear()
    mc_cache._fallback_cache.clear()
    await engine.dispose()


def _client() -> AsyncClient:
    return AsyncClient(transport=ASGITransport(app=app), base_url="http://test")


@pytest.fixture
def bot(monkeypatch):
    b = SimpleNamespace(send_message=AsyncMock())
    monkeypatch.setattr(runtime, "bot", b)
    monkeypatch.setattr(settings, "ADMIN_CHAT_ID", ADMIN_CHAT)
    return b


def test_ip_masking():
    assert mask_ip("185.12.33.44") == "185.12.*.*"
    assert mask_ip("2a02:6b8:abcd::1") == "2a02:6b8:****"
    assert mask_ips_in_text("🟢 Вход (IP: 10.0.0.7, Java 2FA)") == "🟢 Вход (IP: 10.0.*.*, Java 2FA)"


@pytest.mark.asyncio
async def test_player_details_and_ip_visibility(factory):
    async with factory() as session:
        session.add(MinecraftServerAccess(
            user_id=PLAYER, server_slug="northgrid-vanilla", platform="java", mc_nickname="Steve",
            status="approved", request_reason="SE-2405", reviewed_at=NOW,
        ))
        session.add(MinecraftPlaySession(
            server_id="northgrid-vanilla", player_uuid="u1", user_id=PLAYER,
            started_at=NOW - timedelta(hours=3), ended_at=NOW - timedelta(hours=1), duration_sec=7200,
        ))
        session.add(MinecraftPlaySession(
            server_id="northgrid-vanilla", player_uuid="u1", user_id=PLAYER, started_at=NOW - timedelta(minutes=10),
        ))
        await log_audit_event(session, "auth", "🟢 Вход в MC (northgrid-vanilla): Steve (IP: 185.12.33.44, Java 2FA)",
                              actor_tg_id=PLAYER, mc_nickname="Steve")
        # A rejected login is logged with the nickname only.
        await log_audit_event(session, "auth", "🚫 Отказ входа MC (northgrid-vanilla): steve (IP: 91.1.2.3) — NOT_APPROVED",
                              mc_nickname="steve")
        await log_audit_event(session, "auth", "🟢 Вход в MC: Alex (IP: 1.1.1.1)", actor_tg_id=999, mc_nickname="Alex")
        await log_audit_event(session, "nickname", "✏️ Смена ника: OldSteve → Steve (#42)", actor_tg_id=PLAYER)
        await session.commit()

    async with _client() as ac:
        res = await ac.post(f"/api/admin/minecraft/players/{PLAYER}/ban",
                            json={"reason": "Гриферство", "duration_minutes": 60}, headers=_auth(HEAD))
        assert res.status_code == 200
        full = (await ac.get(f"/api/admin/minecraft/players/{PLAYER}/details", headers=_auth(HEAD))).json()
        masked = (await ac.get(f"/api/admin/minecraft/players/{PLAYER}/details", headers=_auth(DISC))).json()
        denied = await ac.get(f"/api/admin/minecraft/players/{PLAYER}/details", headers=_auth(SMM))
        missing = await ac.get("/api/admin/minecraft/players/777/details", headers=_auth(HEAD))
        logs = (await ac.get("/api/admin/logs/audit", headers=_auth(DISC))).json()

    assert denied.status_code == 403 and missing.status_code == 404
    assert full["can_view_ips"] is True and masked["can_view_ips"] is False
    assert full["ips"] == ["185.12.33.44", "91.1.2.3"]
    assert masked["ips"] == ["185.12.*.*", "91.1.*.*"]
    assert len(full["logins"]) == 2 and all("Alex" not in r["summary"] for r in full["logins"])
    assert "185.12.33.44" not in json.dumps(masked, ensure_ascii=False)

    assert full["ban"]["active"] is True and full["ban"]["reason"] == "Гриферство" and full["ban"]["until"]
    assert full["moderation"][0]["summary"].startswith("🔨 Бан игрока #42") and full["moderation"][0]["actor"] == "@head"
    assert full["nicknames"][0]["summary"].startswith("✏️ Смена ника")
    assert full["online"]["server_id"] == "northgrid-vanilla"
    assert full["stats"]["sessions_count"] == 2 and full["stats"]["total_sec"] >= 7200 + 600
    assert full["access"][0]["request_reason"] == "SE-2405"
    assert len(full["sessions"]) == 2 and full["sessions"][0]["ended_at"] is None

    events = " ".join(e["event"] for e in logs["items"])
    assert "Вход в MC" in events and "185.12.*.*" in events and "185.12.33.44" not in events


@pytest.mark.asyncio
async def test_kick_and_message(factory):
    async with _client() as ac:
        with patch("web.api.minecraft_admin_ext.push_kick", AsyncMock(return_value=(True, "OK"))) as kick:
            res = await ac.post(f"/api/admin/minecraft/players/{PLAYER}/kick", json={"reason": "AFK"}, headers=_auth(DISC))
        assert res.json() == {"delivered": True, "detail": "Доставлено на сервер"}
        assert kick.await_args.args[0] == PLAYER and kick.await_args.args[2] == "AFK"

        with patch("web.api.minecraft_admin_ext.push_message", AsyncMock(return_value=(False, "HTTP 409"))) as msg:
            res = await ac.post(f"/api/admin/minecraft/players/{PLAYER}/message", json={"message": "Привет"}, headers=_auth(HEAD))
        assert res.json() == {"delivered": False, "detail": "Игрок сейчас не в сети"}
        assert msg.await_args.kwargs["sender"] == "Админ @head"

        too_long = await ac.post(f"/api/admin/minecraft/players/{PLAYER}/message", json={"message": "x" * 257}, headers=_auth(HEAD))
        assert too_long.status_code == 422
        smm = await ac.post(f"/api/admin/minecraft/players/{PLAYER}/kick", json={}, headers=_auth(SMM))
        assert smm.status_code == 403

    async with factory() as session:
        rows = (await session.execute(select(AuditLog).where(AuditLog.category == "moderation").order_by(AuditLog.id))).scalars().all()
    assert [r.target_tg_id for r in rows] == [PLAYER, PLAYER]
    assert "Кик" in rows[0].summary and "не доставлено" in rows[1].summary


@pytest.mark.asyncio
async def test_monitoring_chart_buckets_and_backups(factory):
    async with factory() as session:
        for minute in range(30):
            session.add(MinecraftServerMetric(
                server_id="srv", created_at=NOW - timedelta(minutes=minute),
                tps=20.0 if minute % 2 else 18.0, mspt=12.0, online_count=minute % 7, max_players=50,
            ))
        session.add(MinecraftServerMetric(server_id="srv", created_at=NOW - timedelta(days=3), tps=10.0, online_count=1))
        session.add(MinecraftServerMetric(server_id="other", created_at=NOW, tps=5.0, online_count=40))
        session.add(MinecraftBackup(server_id="srv", created_at=NOW - timedelta(hours=30), status="success", size_mb=900))
        session.add(MinecraftBackup(server_id="srv", created_at=NOW - timedelta(hours=2), status="failed", message="disk full"))
        await session.commit()

    async with _client() as ac:
        day = (await ac.get("/api/admin/minecraft/monitoring", params={"server_id": "srv"}, headers=_auth(DISC))).json()
        week = (await ac.get("/api/admin/minecraft/monitoring", params={"server_id": "srv", "range": "7d"}, headers=_auth(DISC))).json()
        bad = await ac.get("/api/admin/minecraft/monitoring", params={"server_id": "srv", "range": "1y"}, headers=_auth(DISC))

    assert bad.status_code == 422
    assert day["bucket_sec"] == 300 and 6 <= len(day["points"]) <= 7
    assert day["summary"]["samples"] == 30 and day["summary"]["min_tps"] == 18.0 and day["summary"]["peak_online"] == 6
    assert all(18.0 <= p["tps"] <= 20.0 for p in day["points"])
    assert week["bucket_sec"] == 1800 and week["summary"]["samples"] == 31 and week["summary"]["min_tps"] == 10.0
    assert [b["status"] for b in day["backups"]] == ["failed", "success"]
    assert day["backup_status"]["stale"] is True and day["backup_status"]["max_age_hours"] == 26


@pytest.mark.asyncio
async def test_alerts_down_tps_backup_with_suppression_and_recovery(factory, bot):
    async with factory() as session:
        session.add(MinecraftServer(server_id="srv", name="Vanilla+", public_address="a", game_host="h",
                                    last_seen_at=NOW - timedelta(minutes=5)))
        await session.commit()

    async def check(at):
        async with factory() as session:
            return await run_alert_checks(session, at)

    # Planned restart: no "down" alert during the grace period.
    await set_stopping("srv", "restart", 300)
    assert await check(NOW) == []
    mc_cache._fallback_cache.clear()

    sent = await check(NOW)
    assert len(sent) == 1 and "Сервер не отвечает: Vanilla+" in sent[0]
    assert await check(NOW + timedelta(minutes=1)) == []  # suppressed for 30 minutes

    # Server is back, but TPS is low for 3 minutes in a row.
    async with factory() as session:
        srv = (await session.execute(select(MinecraftServer))).scalar_one()
        srv.last_seen_at = NOW
        for minute, tps in ((0, 12.0), (1, 13.5), (2, 11.0)):
            session.add(MinecraftServerMetric(server_id="srv", created_at=NOW - timedelta(minutes=minute), tps=tps))
        await session.commit()
    sent = await check(NOW)
    assert any("Восстановлено: Vanilla+" in t for t in sent)
    assert any("Низкий TPS: Vanilla+" in t for t in sent)

    async with factory() as session:
        session.add(MinecraftServerMetric(server_id="srv", created_at=NOW + timedelta(seconds=30), tps=19.8))
        session.add(MinecraftBackup(server_id="srv", created_at=NOW - timedelta(hours=27), status="success"))
        await session.commit()
    sent = await check(NOW + timedelta(seconds=40))
    assert any("Восстановлено" in t and "низкий tps" in t for t in sent)
    assert any("Нет свежего бэкапа: Vanilla+" in t for t in sent)

    assert all(c.kwargs["chat_id"] == ADMIN_CHAT for c in bot.send_message.await_args_list)


@pytest.mark.asyncio
async def test_failed_backup_event_alerts_admins(factory, bot, monkeypatch):
    monkeypatch.setattr(settings, "MC_SERVER_API_SECRET", "s3")
    body = {"event": "backup_completed", "server_id": "northgrid-vanilla", "status": "failed", "message": "disk full"}
    async with _client() as ac:
        for _ in range(2):
            res = await ac.post("/api/server/events", json=body, headers={"Authorization": "Bearer s3"})
            assert res.status_code == 200
    assert bot.send_message.await_count == 1
    assert "Бэкап завершился ошибкой" in bot.send_message.await_args.kwargs["text"]
    assert "disk full" in bot.send_message.await_args.kwargs["text"]


@pytest.mark.asyncio
async def test_expired_temp_bans_are_released(factory):
    async with factory() as session:
        player = (await session.execute(select(User).where(User.telegram_id == PLAYER))).scalar_one()
        player.is_banned, player.ban_reason, player.banned_until = True, "spam", NOW - timedelta(minutes=1)
        session.add(User(telegram_id=43, username="perm", role="student", is_banned=True, ban_reason="cheats"))
        session.add(User(telegram_id=44, username="later", role="student", is_banned=True,
                         banned_until=NOW + timedelta(days=1)))
        await session.commit()

    with patch("services.minecraft_access_service.push_unban", AsyncMock(return_value=(True, "OK"))) as unban:
        async with factory() as session:
            assert await release_expired_bans(session, NOW) == 1
    assert unban.await_args.kwargs["telegram_id"] == PLAYER

    async with factory() as session:
        users = {u.telegram_id: u for u in (await session.execute(select(User))).scalars().all()}
        log = (await session.execute(select(AuditLog).where(AuditLog.category == "ban"))).scalar_one()
    assert users[PLAYER].is_banned is False
    assert users[43].is_banned is True and users[44].is_banned is True
    assert log.target_tg_id == PLAYER and "истёк" in log.summary
