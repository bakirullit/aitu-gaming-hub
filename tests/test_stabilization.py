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
    for svc in ("app", "postgres", "redis", "caddy"):
        assert services[svc]["restart"] == "unless-stopped"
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
    from common.models.minecraft import MinecraftServerAccess, format_mc_nickname_for_platform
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
        assert r_unapproved.json() == {"allow": False, "code": "NOT_APPROVED"}

        r_bedrock = await client.post(
            "/api/v1/mc/verify",
            headers=headers,
            json={"server_slug": "northgrid-vanilla", "nickname": ".BedrockHero", "uuid": "u2", "ip": "5.6.7.8", "is_bedrock": True, "xuid": "999"},
        )
        assert r_bedrock.json() == {"allow": True, "code": "OK"}

        r_java_1 = await client.post(
            "/api/v1/mc/verify",
            headers=headers,
            json={"server_slug": "northgrid-vanilla", "nickname": "JavaHero", "uuid": "u1", "ip": "1.2.3.4", "is_bedrock": False},
        )
        assert r_java_1.json() == {"allow": False, "code": "REQUIRE_2FA"}

        await mc_api._cache_set("mc:session:northgrid-vanilla:javahero", "1.2.3.4", ex=21600)
        r_java_2 = await client.post(
            "/api/v1/mc/verify",
            headers=headers,
            json={"server_slug": "northgrid-vanilla", "nickname": "JavaHero", "uuid": "u1", "ip": "1.2.3.4", "is_bedrock": False},
        )
        assert r_java_2.json() == {"allow": True, "code": "OK"}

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
        assert r_dup.json() == {"allow": True, "code": "OK"}

    app.dependency_overrides.clear()
    await engine.dispose()

