from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock, patch
import pytest
import yaml
from sqlalchemy import select
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from common.database.base import Base
from common.models.chat import TelegramChat
from core.config import Settings
from core.routers.chat_events import track_active_group_chat


def test_enable_minecraft_defaults_true(monkeypatch):
    monkeypatch.delenv("ENABLE_MINECRAFT", raising=False)
    cfg = Settings(_env_file=None)
    assert cfg.ENABLE_MINECRAFT is True


def test_docker_compose_memory_limits_and_redis():
    with open("docker-compose.yml", "r", encoding="utf-8") as f:
        compose = yaml.safe_load(f)

    services = compose["services"]
    assert services["app"]["mem_limit"] == "1024m"
    assert services["postgres"]["mem_limit"] == "512m"
    assert services["redis"]["mem_limit"] == "256m"
    assert services["caddy"]["mem_limit"] == "256m"
    assert "--maxmemory 192mb" in services["redis"]["command"]
    assert "--maxmemory-policy allkeys-lru" in services["redis"]["command"]


@pytest.mark.asyncio
async def test_track_active_group_chat_redis_dedup():
    engine = create_async_engine("sqlite+aiosqlite:///:memory:", echo=False)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    session_factory = async_sessionmaker(engine, expire_on_commit=False)

    redis_store = {}
    mock_redis = MagicMock()
    mock_redis.get = AsyncMock(side_effect=lambda k: redis_store.get(k))

    async def fake_setex(k, ttl, v):
        redis_store[k] = v
        return True

    mock_redis.setex = AsyncMock(side_effect=fake_setex)

    msg = SimpleNamespace(
        chat=SimpleNamespace(
            id=-100555666777,
            type="supergroup",
            title="AITU CS2 Chat",
            full_name="AITU CS2 Chat",
            username="aitu_cs2",
        )
    )

    with patch("core.lifespan.runtime", SimpleNamespace(redis=mock_redis)):
        async with session_factory() as session:
            await track_active_group_chat(msg, session)
            await session.commit()

        mock_redis.setex.assert_awaited_once_with("chat_seen:-100555666777", 3600, "1")

        async with session_factory() as session:
            chat = (
                await session.execute(
                    select(TelegramChat).where(TelegramChat.chat_id == -100555666777)
                )
            ).scalar_one_or_none()
            assert chat is not None
            assert chat.is_active is True
            assert chat.title == "AITU CS2 Chat"
            assert chat.chat_type == "supergroup"

            await track_active_group_chat(msg, session)
            mock_redis.setex.assert_awaited_once()

    await engine.dispose()


@pytest.mark.asyncio
async def test_v1_mc_verify_java_2fa_and_bedrock_bypass():
    from httpx import ASGITransport, AsyncClient
    from common.models.minecraft import MinecraftServerAccess, format_mc_nickname_for_platform, offline_player_uuid
    from common.models.user import User
    from core.config import settings
    from main import app
    from web.api.dependencies import get_db_session
    from web.api import minecraft as mc_api

    engine = create_async_engine("sqlite+aiosqlite:///:memory:", echo=False)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    session_factory = async_sessionmaker(engine, expire_on_commit=False)

    async def override_db():
        async with session_factory() as session:
            yield session

    app.dependency_overrides[get_db_session] = override_db
    mc_api._fallback_cache.clear()

    async with session_factory() as session:
        u_java = User(telegram_id=50001, username="java_user", first_name="Java", role="student", is_verified=True)
        u_bedrock = User(telegram_id=50002, username="bedrock_user", first_name="Bedrock", role="guest", is_verified=False)
        session.add_all([u_java, u_bedrock])
        await session.flush()
        session.add_all([
            MinecraftServerAccess(
                user_id=50001,
                server_slug="northgrid-vanilla",
                platform="java",
                mc_nickname=format_mc_nickname_for_platform("JavaHero", "java"),
                status="approved",
            ),
            MinecraftServerAccess(
                user_id=50002,
                server_slug="northgrid-vanilla",
                platform="bedrock",
                mc_nickname=format_mc_nickname_for_platform("BedrockHero", "bedrock"),
                status="approved",
            ),
        ])
        await session.commit()

    headers = {"X-Internal-Token": settings.MC_INTERNAL_TOKEN}
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        r_unapproved = await client.post(
            "/api/v1/mc/verify",
            headers=headers,
            json={"server_slug": "northgrid-modded", "nickname": "JavaHero", "uuid": "u1", "ip": "1.2.3.4", "is_bedrock": False},
        )
        assert r_unapproved.status_code == 200
        assert r_unapproved.json()["allow"] is False
        assert r_unapproved.json()["code"] == "NOT_APPROVED"

        r_bedrock = await client.post(
            "/api/v1/mc/verify",
            headers=headers,
            json={"server_slug": "northgrid-vanilla", "nickname": ".BedrockHero", "uuid": "u2", "ip": "5.6.7.8", "is_bedrock": True, "xuid": "999"},
        )
        assert r_bedrock.json()["allow"] is True
        assert r_bedrock.json()["code"] == "OK"
        assert r_bedrock.json()["uuid"] is not None

        r_java_1 = await client.post(
            "/api/v1/mc/verify",
            headers=headers,
            json={"server_slug": "northgrid-vanilla", "nickname": "JavaHero", "uuid": "u1", "ip": "1.2.3.4", "is_bedrock": False},
        )
        assert r_java_1.json()["allow"] is False
        assert r_java_1.json()["code"] == "REQUIRE_2FA"

        await mc_api._cache_set("mc:session:northgrid-vanilla:javahero", "1.2.3.4", ex=21600)
        r_java_2 = await client.post(
            "/api/v1/mc/verify",
            headers=headers,
            json={"server_slug": "northgrid-vanilla", "nickname": "JavaHero", "uuid": "u1", "ip": "1.2.3.4", "is_bedrock": False},
        )
        assert r_java_2.json()["allow"] is True
        assert r_java_2.json()["code"] == "OK"
        assert r_java_2.json()["uuid"] is not None

        async with session_factory() as session:
            u_dup = User(telegram_id=50003, username="dup_user", first_name="Dup", role="guest", is_verified=False)
            session.add(u_dup)
            await session.flush()
            session.add(
                MinecraftServerAccess(
                    user_id=50003,
                    server_slug="northgrid-vanilla",
                    platform="java",
                    mc_nickname="JavaHero",
                    status="rejected",
                )
            )
            await session.commit()

        r_dup = await client.post(
            "/api/v1/mc/verify",
            headers=headers,
            json={"server_slug": "northgrid-vanilla", "nickname": "JavaHero", "uuid": "u1", "ip": "1.2.3.4", "is_bedrock": False},
        )
        assert r_dup.status_code == 200
        dup_data = r_dup.json()
        assert dup_data["allow"] is True
        assert dup_data["code"] == "OK"
        assert dup_data["uuid"] == offline_player_uuid("JavaHero")

    app.dependency_overrides.clear()
    await engine.dispose()


@pytest.mark.asyncio
async def test_mc_registration_auto_whitelist_and_nick_change_preserves_uuid():
    from common.models.minecraft import MinecraftServerAccess, offline_player_uuid
    from common.models.user import User
    from core.context import CoreContext
    from plugins.minecraft.router import MinecraftRegSG, setup_minecraft_routes
    from services.minecraft_access_service import set_mc_nickname

    engine = create_async_engine("sqlite+aiosqlite:///:memory:", echo=False)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    session_factory = async_sessionmaker(engine, expire_on_commit=False)

    class DummyState:
        def __init__(self, initial=None):
            self.data = dict(initial or {})
            self.state = None

        async def update_data(self, **kwargs):
            self.data.update(kwargs)

        async def get_data(self):
            return dict(self.data)

        async def set_state(self, state):
            self.state = state

        async def clear(self):
            self.state = None
            self.data.clear()

    nav = MagicMock()
    nav.register_screen_renderer = MagicMock()
    nav.render = AsyncMock()
    core = CoreContext(
        bot=None,
        dp=MagicMock(),
        redis=None,
        db_session_factory=session_factory,
        event_bus=MagicMock(),
        navigator=nav,
        settings=Settings(_env_file=None),
        logger=MagicMock(),
    )
    router = setup_minecraft_routes(core)
    nick_handler = next(h.callback for h in router.message.handlers if h.callback.__name__ == "mc_reg_nickname")

    msg_auto = MagicMock()
    msg_auto.from_user = SimpleNamespace(id=70001, username="auto_user")
    msg_auto.chat = SimpleNamespace(id=70001)
    msg_auto.text = "AutoNick"
    msg_auto.answer = AsyncMock()

    state_auto = DummyState({"full_name": "Ivan Ivanov", "phone": "+77001112233", "is_phone_shared": True})
    async with session_factory() as session:
        await nick_handler(msg_auto, state_auto, session)

    async with session_factory() as session:
        u_auto = (await session.execute(select(User).where(User.telegram_id == 70001))).scalar_one()
        expected_uuid = offline_player_uuid("AutoNick")
        assert u_auto.is_phone_shared is True
        assert u_auto.mc_uuid == expected_uuid
        acc_auto = (
            await session.execute(select(MinecraftServerAccess).where(MinecraftServerAccess.user_id == 70001))
        ).scalars().all()
        assert len(acc_auto) == 2
        assert all(a.status == "approved" for a in acc_auto)

        await set_mc_nickname(session=session, redis=None, telegram_id=70001, new_nickname="NewAutoNick")

    async with session_factory() as session:
        u_after = (await session.execute(select(User).where(User.telegram_id == 70001))).scalar_one()
        assert u_after.minecraft_nickname == "NewAutoNick"
        assert u_after.mc_uuid == expected_uuid
        acc_after = (
            await session.execute(select(MinecraftServerAccess).where(MinecraftServerAccess.user_id == 70001))
        ).scalars().all()
        assert all(a.mc_nickname == "NewAutoNick" and a.status == "approved" for a in acc_after)

    msg_manual = MagicMock()
    msg_manual.from_user = SimpleNamespace(id=70002, username="manual_user")
    msg_manual.chat = SimpleNamespace(id=70002)
    msg_manual.text = "ManualNick"
    msg_manual.answer = AsyncMock()

    state_manual = DummyState({"full_name": "Petr Petrov", "phone": "+77009998877", "is_phone_shared": False})
    async with session_factory() as session:
        await nick_handler(msg_manual, state_manual, session)

    async with session_factory() as session:
        acc_manual = (
            await session.execute(select(MinecraftServerAccess).where(MinecraftServerAccess.user_id == 70002))
        ).scalars().all()
        assert len(acc_manual) == 2
        assert all(a.status == "pending" for a in acc_manual)

    await engine.dispose()


@pytest.mark.asyncio
async def test_mc_chat_configs_and_notifications():
    from httpx import ASGITransport, AsyncClient
    from main import app
    from web.api.dependencies import get_current_admin, get_db_session
    from web.api import minecraft as mc_api

    engine = create_async_engine("sqlite+aiosqlite:///:memory:", echo=False)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    session_factory = async_sessionmaker(engine, expire_on_commit=False)

    async def override_db():
        async with session_factory() as session:
            yield session

    app.dependency_overrides[get_current_admin] = lambda: SimpleNamespace(telegram_id=1, role="head_admin", is_admin=True)
    app.dependency_overrides[get_db_session] = override_db
    mc_api._fallback_cache.clear()

    mock_bot = SimpleNamespace(send_message=AsyncMock())
    with patch("web.api.minecraft.runtime", SimpleNamespace(redis=None, bot=mock_bot)):
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
            r_put = await client.put(
                "/api/admin/minecraft/configs",
                json={"server_chat_id": -100111222, "staff_chat_id": -100333444},
            )
            assert r_put.status_code == 200
            assert r_put.json() == {"server_chat_id": -100111222, "staff_chat_id": -100333444}

            r_get = await client.get("/api/admin/minecraft/configs")
            assert r_get.status_code == 200
            assert r_get.json() == {"server_chat_id": -100111222, "staff_chat_id": -100333444}

            r_notify = await client.post(
                "/api/admin/minecraft/notify",
                json={"event_type": "restart", "server_id": "northgrid-vanilla", "minutes": 5},
            )
            assert r_notify.status_code == 200
            mock_bot.send_message.assert_awaited_once()
            assert mock_bot.send_message.call_args.kwargs["chat_id"] == -100111222

    app.dependency_overrides.clear()
    await engine.dispose()


@pytest.mark.asyncio
async def test_mc_wl_decision_rejects_non_admin_outside_staff_chat():
    from common.models.minecraft import MinecraftServerAccess
    from common.models.user import User
    from core.context import CoreContext
    from plugins.minecraft.router import setup_minecraft_routes
    from web.api import minecraft as mc_api

    engine = create_async_engine("sqlite+aiosqlite:///:memory:", echo=False)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    session_factory = async_sessionmaker(engine, expire_on_commit=False)
    mc_api._fallback_cache.clear()

    async with session_factory() as session:
        regular_user = User(telegram_id=80001, username="regular", first_name="Reg", role="guest", is_verified=False)
        applicant = User(telegram_id=80002, username="applicant", first_name="App", role="guest", is_verified=False)
        session.add_all([regular_user, applicant])
        await session.flush()
        acc = MinecraftServerAccess(
            user_id=80002,
            server_slug="northgrid-vanilla",
            platform="java",
            mc_nickname="AppNick",
            status="pending",
        )
        session.add(acc)
        await session.commit()
        await session.refresh(acc)
        acc_id = acc.id

    core = CoreContext(
        bot=None,
        dp=MagicMock(),
        redis=None,
        db_session_factory=session_factory,
        event_bus=MagicMock(),
        navigator=MagicMock(),
        settings=Settings(_env_file=None),
        logger=MagicMock(),
    )
    router = setup_minecraft_routes(core)
    wl_handler = next(h.callback for h in router.callback_query.handlers if h.callback.__name__ == "cb_mc_server_wl_decision")

    callback = MagicMock()
    callback.from_user = SimpleNamespace(id=80001, username="regular")
    callback.data = f"mc_wl:approve:{acc_id}"
    callback.message = MagicMock(chat=SimpleNamespace(id=80001))
    callback.answer = AsyncMock()

    async with session_factory() as session:
        await wl_handler(callback, session)

    callback.answer.assert_awaited_once_with("⛔ Недостаточно прав для этого действия", show_alert=True)

    async with session_factory() as session:
        acc_after = (await session.execute(select(MinecraftServerAccess).where(MinecraftServerAccess.id == acc_id))).scalar_one()
        assert acc_after.status == "pending"

    await engine.dispose()


@pytest.mark.asyncio
async def test_v1_mc_verify_concurrent_requests_send_single_2fa():
    import asyncio
    from httpx import ASGITransport, AsyncClient
    from common.models.minecraft import MinecraftServerAccess
    from common.models.user import User
    from core.config import settings
    from main import app
    from web.api.dependencies import get_db_session
    from web.api import minecraft as mc_api

    engine = create_async_engine("sqlite+aiosqlite:///:memory:", echo=False)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    session_factory = async_sessionmaker(engine, expire_on_commit=False)

    async def override_db():
        async with session_factory() as session:
            yield session

    app.dependency_overrides[get_db_session] = override_db
    mc_api._fallback_cache.clear()

    async with session_factory() as session:
        session.add(User(telegram_id=90001, username="race_user", first_name="Race", role="student", is_verified=True))
        await session.flush()
        session.add(
            MinecraftServerAccess(
                user_id=90001,
                server_slug="northgrid-vanilla",
                platform="java",
                mc_nickname="RaceHero",
                status="approved",
            )
        )
        await session.commit()

    mock_bot = SimpleNamespace(send_message=AsyncMock())
    headers = {"X-Internal-Token": settings.MC_INTERNAL_TOKEN}
    body = {"server_slug": "northgrid-vanilla", "nickname": "RaceHero", "uuid": "u1", "ip": "1.2.3.4", "is_bedrock": False}

    with patch("web.api.minecraft.runtime", SimpleNamespace(redis=None, bot=mock_bot)):
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
            r1, r2 = await asyncio.gather(
                client.post("/api/v1/mc/verify", headers=headers, json=body),
                client.post("/api/v1/mc/verify", headers=headers, json=body),
            )
            assert r1.status_code == 200 and r2.status_code == 200
            assert r1.json()["code"] == "REQUIRE_2FA"
            assert r2.json()["code"] == "REQUIRE_2FA"
            assert mock_bot.send_message.await_count == 1

    app.dependency_overrides.clear()
    await engine.dispose()


@pytest.mark.asyncio
async def test_disciplines_discord_button_uses_platform_settings():
    from core.context import CoreContext
    from plugins.disciplines.router import setup_disciplines_routes
    from services.platform_settings_service import save_platform_settings

    engine = create_async_engine("sqlite+aiosqlite:///:memory:", echo=False)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    session_factory = async_sessionmaker(engine, expire_on_commit=False)

    await save_platform_settings({"discord_url": "https://discord.gg/custom-northgrid"})

    nav = MagicMock()
    nav.register_screen_renderer = MagicMock()
    nav.render = AsyncMock()
    core = CoreContext(
        bot=None,
        dp=MagicMock(),
        redis=None,
        db_session_factory=session_factory,
        event_bus=MagicMock(),
        navigator=nav,
        settings=Settings(_env_file=None),
        logger=MagicMock(),
    )
    router = setup_disciplines_routes(core)
    handler = next(h.callback for h in router.callback_query.handlers if h.callback.__name__ == "cb_disciplines_catalog_home")

    callback = MagicMock()
    callback.from_user = SimpleNamespace(id=101)
    callback.message = MagicMock(chat=SimpleNamespace(id=101))
    callback.answer = AsyncMock()

    async with session_factory() as session:
        await handler(callback, session)

    rendered_screen = nav.render.call_args.kwargs["screen"]
    buttons = [b for row in rendered_screen.reply_markup.inline_keyboard for b in row]
    assert any(b.url == "https://discord.gg/custom-northgrid" for b in buttons)

    await engine.dispose()


@pytest.mark.asyncio
async def test_smart_onboarding_skips_filled_steps_and_uses_single_message():
    from common.models.user import User
    from core.context import CoreContext
    from plugins.minecraft.router import MinecraftRegSG, setup_minecraft_routes

    engine = create_async_engine("sqlite+aiosqlite:///:memory:", echo=False)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    session_factory = async_sessionmaker(engine, expire_on_commit=False)

    async with session_factory() as session:
        session.add(
            User(
                telegram_id=66001,
                username="smart_user",
                full_name="Askar Askarov",
                phone_number="+77005554433",
                is_phone_shared=True,
                role="student",
                is_verified=True,
            )
        )
        await session.commit()

    class DummyState:
        def __init__(self):
            self.data = {}
            self.state = None

        async def update_data(self, **kwargs):
            self.data.update(kwargs)

        async def get_data(self):
            return dict(self.data)

        async def set_state(self, state):
            self.state = state

        async def clear(self):
            self.state = None
            self.data.clear()

    mock_bot = SimpleNamespace(
        edit_message_text=AsyncMock(),
        send_message=AsyncMock(),
        delete_message=AsyncMock(),
    )
    nav = MagicMock()
    nav.register_screen_renderer = MagicMock()
    nav.render = AsyncMock()
    core = CoreContext(
        bot=mock_bot,
        dp=MagicMock(),
        redis=None,
        db_session_factory=session_factory,
        event_bus=MagicMock(),
        navigator=nav,
        settings=Settings(_env_file=None),
        logger=MagicMock(),
    )
    mc_router = setup_minecraft_routes(core)
    home_cb = [h.callback for h in mc_router.callback_query.handlers if h.callback.__name__ == "cb_minecraft_home"][-1]
    nick_msg_handler = [h.callback for h in mc_router.message.handlers if h.callback.__name__ == "mc_reg_nickname"][-1]

    state = DummyState()
    cb = MagicMock()
    cb.from_user = SimpleNamespace(id=66001, username="smart_user")
    cb.message = MagicMock(chat=SimpleNamespace(id=66001), message_id=900)
    cb.answer = AsyncMock()

    async with session_factory() as session:
        await home_cb(cb, session, state)

    assert state.state == MinecraftRegSG.mc_nickname
    assert state.data["prompt_msg_id"] == 900
    mock_bot.edit_message_text.assert_awaited_once()
    assert "Minecraft-никнейм" in mock_bot.edit_message_text.call_args.kwargs["text"]
    mock_bot.send_message.assert_not_awaited()

    msg = MagicMock()
    msg.from_user = SimpleNamespace(id=66001, username="smart_user")
    msg.chat = SimpleNamespace(id=66001)
    msg.text = "SmartSteve"
    msg.delete = AsyncMock()

    async with session_factory() as session:
        await nick_msg_handler(msg, state, session)

    msg.delete.assert_awaited_once()
    assert mock_bot.edit_message_text.await_count == 2
    final_edit_text = mock_bot.edit_message_text.call_args.kwargs["text"]
    assert "Вы добавлены в вайтлист" in final_edit_text
    mock_bot.send_message.assert_not_awaited()

    await engine.dispose()


class _FakeListRedis:
    def __init__(self) -> None:
        self.kv: dict[str, str] = {}
        self.lists: dict[str, list[str]] = {}

    async def get(self, key: str):
        return self.kv.get(key)

    async def set(self, key: str, value: str, ex: int | None = None, nx: bool = False):
        if nx and key in self.kv:
            return False
        self.kv[key] = value
        return True

    async def delete(self, *keys: str):
        for k in keys:
            self.kv.pop(k, None)
            self.lists.pop(k, None)

    async def rpush(self, key: str, value: str):
        self.lists.setdefault(key, []).append(value)

    async def expire(self, key: str, seconds: int):
        return True

    async def lrange(self, key: str, start: int, end: int):
        items = self.lists.get(key, [])
        if end == -1:
            return list(items[start:])
        return list(items[start : end + 1])


@pytest.mark.asyncio
async def test_ban_kicks_notifies_dm_and_blocks_v1_verify(monkeypatch):
    from datetime import datetime, timedelta, timezone
    from unittest.mock import AsyncMock, patch
    from fastapi import FastAPI
    from fastapi.testclient import TestClient
    from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine
    from common.config import settings
    from common.models.base import Base
    from common.models.minecraft import MinecraftServerAccess
    from common.models.user import User
    from core.lifespan import runtime
    from services.minecraft_access_service import ban_player
    from web.api.dependencies import get_db_session
    from web.api.minecraft import (
        MinecraftServerHeartbeatPayload,
        heartbeat_minecraft_server,
        mc_v1_router,
    )

    engine = create_async_engine("sqlite+aiosqlite:///:memory:")
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    session_factory = async_sessionmaker(engine, expire_on_commit=False)

    async with session_factory() as session:
        session.add(
            User(
                telegram_id=77001,
                username="banned_guy",
                full_name="Banned Guy",
                minecraft_nickname="BadSteve",
                mc_uuid="11111111-2222-3333-4444-555555555555",
                is_verified=True,
                is_whitelisted=True,
            )
        )
        session.add(
            MinecraftServerAccess(
                user_id=77001,
                server_slug="northgrid-vanilla",
                platform="java",
                mc_nickname="BadSteve",
                status="approved",
            )
        )
        await session.commit()

    fake_redis = _FakeListRedis()
    fake_bot = AsyncMock()
    fake_bot.send_message = AsyncMock()
    monkeypatch.setattr(runtime, "redis", fake_redis)
    monkeypatch.setattr(runtime, "bot", fake_bot)
    monkeypatch.setattr(settings, "MC_INTERNAL_TOKEN", "test-internal-secret")
    monkeypatch.setattr(settings, "MC_SERVER_API_SECRET", "test-internal-secret")

    with patch("services.minecraft_access_service.push_ban", new_callable=AsyncMock, return_value=(True, "OK")):
        async with session_factory() as session:
            banned_user, _ = await ban_player(
                session=session,
                redis=fake_redis,
                telegram_id=77001,
                reason="Гриферство",
                duration_minutes=120,
            )

    assert banned_user.is_banned is True
    assert banned_user.ban_reason == "Гриферство"
    assert banned_user.banned_until is not None

    # Bot sent DM about the ban with reason and duration
    fake_bot.send_message.assert_awaited_once()
    dm_kwargs = fake_bot.send_message.call_args.kwargs
    assert dm_kwargs["chat_id"] == 77001
    assert "Гриферство" in dm_kwargs["text"]
    assert "UTC" in dm_kwargs["text"]

    # Heartbeat returns pending kick for northgrid-vanilla
    req = MagicMock()
    req.headers = {"Authorization": "Bearer test-internal-secret"}
    async with session_factory() as session:
        hb_resp = await heartbeat_minecraft_server(
            payload=MinecraftServerHeartbeatPayload(server_id="northgrid-vanilla", online=True),
            request=req,
            session=session,
        )
    assert len(hb_resp["pending_kicks"]) == 1
    assert hb_resp["pending_kicks"][0]["nickname"] == "BadSteve"
    assert "Гриферство" in hb_resp["pending_kicks"][0]["reason"]

    # Subsequent /api/v1/mc/verify is blocked with BANNED, reason & banned_until
    app = FastAPI()
    app.include_router(mc_v1_router, prefix="/api")

    async def _override_db():
        async with session_factory() as s:
            yield s

    app.dependency_overrides[get_db_session] = _override_db
    client = TestClient(app)
    resp = client.post(
        "/api/v1/mc/verify",
        headers={"X-Internal-Token": "test-internal-secret"},
        json={
            "server_slug": "northgrid-vanilla",
            "nickname": "BadSteve",
            "uuid": "11111111-2222-3333-4444-555555555555",
            "ip": "1.2.3.4",
            "is_bedrock": False,
        },
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["allow"] is False
    assert data["code"] == "BANNED"
    assert "Гриферство" in data["reason"]
    assert "UTC" in data["reason"]
    assert data["banned_until"] is not None

    await engine.dispose()


@pytest.mark.asyncio
async def test_whitelist_removal_queues_kick_and_clears_2fa(monkeypatch):
    from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine
    from common.config import settings
    from common.models.base import Base
    from common.models.minecraft import MinecraftServerAccess
    from common.models.user import User
    from core.lifespan import runtime
    from web.api.minecraft import (
        MinecraftAdminWhitelistToggleRequest,
        MinecraftServerHeartbeatPayload,
        admin_toggle_player_whitelist,
        heartbeat_minecraft_server,
    )

    engine = create_async_engine("sqlite+aiosqlite:///:memory:")
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    session_factory = async_sessionmaker(engine, expire_on_commit=False)

    async with session_factory() as session:
        session.add(
            User(
                telegram_id=77002,
                username="wl_removed",
                full_name="WL Removed",
                minecraft_nickname="TempSteve",
                mc_uuid="22222222-2222-3333-4444-555555555555",
                is_verified=True,
                is_whitelisted=True,
            )
        )
        session.add(
            MinecraftServerAccess(
                user_id=77002,
                server_slug="northgrid-vanilla",
                platform="java",
                mc_nickname="TempSteve",
                status="approved",
            )
        )
        await session.commit()

    fake_redis = _FakeListRedis()
    fake_redis.kv["mc:session:northgrid-vanilla:tempsteve"] = "1.2.3.4"
    monkeypatch.setattr(runtime, "redis", fake_redis)
    monkeypatch.setattr(settings, "MC_SERVER_API_SECRET", "test-internal-secret")

    admin_user = SimpleNamespace(telegram_id=999, is_admin=True)
    async with session_factory() as session:
        res = await admin_toggle_player_whitelist(
            telegram_id=77002,
            payload=MinecraftAdminWhitelistToggleRequest(enabled=False, server_id="northgrid-vanilla"),
            session=session,
            admin=admin_user,
        )
    assert res["is_whitelisted"] is False
    assert "mc:session:northgrid-vanilla:tempsteve" not in fake_redis.kv

    req = MagicMock()
    req.headers = {"Authorization": "Bearer test-internal-secret"}
    async with session_factory() as session:
        hb_resp = await heartbeat_minecraft_server(
            payload=MinecraftServerHeartbeatPayload(server_id="northgrid-vanilla", online=True),
            request=req,
            session=session,
        )
    assert len(hb_resp["pending_kicks"]) == 1
    assert hb_resp["pending_kicks"][0]["nickname"] == "TempSteve"
    assert "вайтлист" in hb_resp["pending_kicks"][0]["reason"].lower()

    await engine.dispose()


