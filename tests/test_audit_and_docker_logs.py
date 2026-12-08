from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock, patch
import pytest
import yaml
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from common.config import Settings
from common.database.base import Base
from common.models.user import User
from core.context import CoreContext
from core.docker_logs import clean_log_line, decode_docker_log_stream, filter_log_lines
from plugins.audit.router import setup_audit_routes
from plugins.minecraft.router import setup_minecraft_routes
from services.audit_service import log_audit_event, query_audit_logs
from services.minecraft_access_service import set_mc_nickname


def test_docker_compose_mounts_docker_sock_ro():
    with open("docker-compose.yml", "r", encoding="utf-8") as f:
        compose = yaml.safe_load(f)
    assert "/var/run/docker.sock:/var/run/docker.sock:ro" in compose["services"]["app"]["volumes"]


def test_docker_logs_filtering_ansi_and_secret_masking():
    raw_lines = "\n".join([
        "\x1b[32mINFO:     Started server process\x1b[0m",
        'INFO:     127.0.0.1:1234 - "GET /api/tournaments HTTP/1.1" 200 OK',
        'ERROR:    Exception in ASGI application "HTTP/1.1" 500 Internal Server Error',
        "CRITICAL: BOT_TOKEN=123456:ABC_SECRET_TOKEN_XYZ failed",
    ])

    with patch("core.docker_logs.settings", SimpleNamespace(BOT_TOKEN="123456:ABC_SECRET_TOKEN_XYZ")):
        all_lines = filter_log_lines(raw_lines, mode="all", max_lines=50)
        assert len(all_lines) == 4
        assert "\x1b[" not in all_lines[0]
        assert "123456:ABC_SECRET_TOKEN_XYZ" not in all_lines[3]
        assert "BOT_TOKEN=***" in all_lines[3]

        err_lines = filter_log_lines(raw_lines, mode="errors", max_lines=50)
        assert len(err_lines) == 2
        assert "ERROR:" in err_lines[0]
        assert "CRITICAL:" in err_lines[1]

        api_lines = filter_log_lines(raw_lines, mode="api", max_lines=50)
        assert len(api_lines) == 1
        assert "GET /api/tournaments" in api_lines[0]


def test_decode_docker_multiplexed_stream():
    msg = b"hello world\n"
    frame = bytes([1, 0, 0, 0]) + len(msg).to_bytes(4, "big") + msg
    assert decode_docker_log_stream(frame) == "hello world\n"
    assert clean_log_line("\x1b[31mERR\x1b[0m") == "ERR"


@pytest.mark.asyncio
async def test_audit_logs_registration_nickname_and_filtering():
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
    mc_router = setup_minecraft_routes(core)
    nick_handler = next(h.callback for h in mc_router.message.handlers if h.callback.__name__ == "mc_reg_nickname")

    msg = MagicMock()
    msg.from_user = SimpleNamespace(id=77001, username="audit_user")
    msg.chat = SimpleNamespace(id=77001)
    msg.text = "AuditNick"
    msg.answer = AsyncMock()

    state = DummyState({"full_name": "Audit Test", "phone": "+77001112233", "is_phone_shared": True})
    async with session_factory() as session:
        await nick_handler(msg, state, session)

    async with session_factory() as session:
        await set_mc_nickname(session=session, redis=None, telegram_id=77001, new_nickname="AuditNick2")
        await log_audit_event(session=session, category="admin", summary="Admin test action", actor_tg_id=1, commit=True)

    async with session_factory() as session:
        reg_rows, reg_total = await query_audit_logs(session, categories=["registration"])
        assert reg_total == 1
        assert "AuditNick" in reg_rows[0].summary
        assert "auto-approved" in reg_rows[0].summary

        nick_rows, nick_total = await query_audit_logs(session, categories=["nickname"])
        assert nick_total == 1
        assert "AuditNick → AuditNick2" in nick_rows[0].summary

        all_rows, all_total = await query_audit_logs(session, categories=None)
        assert all_total == 3

    await engine.dispose()


@pytest.mark.asyncio
async def test_audit_plugin_rejects_non_admin():
    engine = create_async_engine("sqlite+aiosqlite:///:memory:", echo=False)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    session_factory = async_sessionmaker(engine, expire_on_commit=False)

    async with session_factory() as session:
        session.add(User(telegram_id=88001, username="guest", first_name="Guest", role="guest", is_verified=False))
        await session.commit()

    nav = MagicMock()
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
    audit_router = setup_audit_routes(core)
    cb_names = ["cb_audit_home", "cb_audit_feed", "cb_docker_menu", "cb_docker_view", "cb_docker_download"]

    for name in cb_names:
        handler = next(h.callback for h in audit_router.callback_query.handlers if h.callback.__name__ == name)
        cb = MagicMock()
        cb.from_user = SimpleNamespace(id=88001)
        cb.data = "audit:docker:view:app:all" if name in ("cb_docker_view", "cb_docker_download") else "audit:feed:all:0"
        cb.message = MagicMock(chat=SimpleNamespace(id=88001))
        cb.answer = AsyncMock()
        async with session_factory() as session:
            await handler(cb, session)
        cb.answer.assert_awaited_once()
        assert cb.answer.call_args.kwargs.get("show_alert") is True
        nav.render.assert_not_awaited()

    await engine.dispose()

