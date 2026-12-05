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


def test_enable_minecraft_defaults_false(monkeypatch):
    monkeypatch.delenv("ENABLE_MINECRAFT", raising=False)
    cfg = Settings(_env_file=None)
    assert cfg.ENABLE_MINECRAFT is False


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

