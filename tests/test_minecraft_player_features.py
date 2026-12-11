"""Stage 3: player statistics, leaderboards, notifications and whitelist requests with reasons."""
import asyncio
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy import select
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from common.config import Settings, settings
from common.database.base import Base
from common.models.minecraft import MinecraftFriendship, MinecraftServer, MinecraftServerAccess
from common.models.minecraft_stats import MinecraftNotificationPrefs, MinecraftPlaySession
from common.models.user import User
from core.context import CoreContext
from main import app
from plugins.minecraft.router import MinecraftAdminSG, MinecraftRegSG, setup_minecraft_routes
from plugins.minecraft.screens import get_minecraft_stats_screen, get_minecraft_top_screen
from services import mc_cache, minecraft_notify
from services.minecraft_player_stats import format_duration, get_leaderboard, get_player_stats
from web.api.dependencies import get_db_session

NOW = datetime(2026, 12, 11, 12, 0, tzinfo=timezone.utc)
ADMIN_CHAT = -100500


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


@pytest.fixture
async def factory(monkeypatch):
    monkeypatch.setattr(mc_cache, "_redis", lambda: None)
    mc_cache._fallback_cache.clear()
    engine = create_async_engine("sqlite+aiosqlite:///:memory:", echo=False)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    f = async_sessionmaker(engine, expire_on_commit=False)
    yield f
    mc_cache._fallback_cache.clear()
    await engine.dispose()


def _play(uid, server, start_ago_h, length_h=None, **kw):
    start = NOW - timedelta(hours=start_ago_h)
    end = start + timedelta(hours=length_h) if length_h is not None else None
    return MinecraftPlaySession(
        server_id=server,
        player_uuid=f"uuid-{uid}",
        user_id=uid,
        started_at=start,
        ended_at=end,
        duration_sec=int(length_h * 3600) if length_h is not None else None,
        **kw,
    )


async def _seed_players(f, count=12):
    async with f() as session:
        for i in range(1, count + 1):
            session.add(User(telegram_id=i, username=f"p{i}", minecraft_nickname=f"Player{i}", role="student"))
        await session.commit()


# --------------------------------------------------------------------------
# Statistics & leaderboard
# --------------------------------------------------------------------------
@pytest.mark.asyncio
async def test_leaderboard_periods_and_viewer_rank(factory):
    await _seed_players(factory)
    async with factory() as session:
        # Players 1..11 played (12 - i) hours yesterday; player 12 played 1 hour 20 days ago.
        for i in range(1, 12):
            session.add(_play(i, "northgrid-vanilla", 24, 12 - i))
        session.add(_play(12, "northgrid-vanilla", 20 * 24, 1))
        # Player 11 also has a session that started 10 days ago and is still running (crossing the week edge).
        session.add(_play(11, "northgrid-modded", 10 * 24))
        await session.commit()

    async with factory() as session:
        week = await get_leaderboard(session, "week", NOW, viewer_id=12)
        month = await get_leaderboard(session, "month", NOW, viewer_id=12)
        all_time = await get_leaderboard(session, "all", NOW, viewer_id=12)

    # Player 11's open session counts only its last 7 days in the weekly board -> 168 h + 1 h, rank 1.
    assert week.entries[0].user_id == 11 and week.entries[0].seconds == (7 * 24 + 1) * 3600
    assert [e.user_id for e in week.entries[1:4]] == [1, 2, 3]
    assert len(week.entries) == 10 and week.me is None  # player 12 did not play this week
    assert month.me is not None and month.me.rank == 12 and month.me.seconds == 3600
    assert all_time.entries[0].seconds == (10 * 24 + 1) * 3600

    screen = get_minecraft_top_screen(month)
    assert "🥇 Player11" in screen.text
    assert "12. <u>Player12</u> — <b>1 ч</b>" in screen.text


@pytest.mark.asyncio
async def test_player_stats(factory):
    await _seed_players(factory, 3)
    async with factory() as session:
        session.add(MinecraftServer(server_id="srv-a", name="Vanilla+", public_address="a", game_host="h"))
        session.add(_play(1, "srv-a", 50, 2))
        session.add(_play(1, "srv-a", 3, 1, end_reason="quit"))
        session.add(_play(1, "northgrid-modded", 40 * 24, 5))
        session.add(_play(2, "srv-a", 2, 1))
        await session.commit()

    async with factory() as session:
        stats = await get_player_stats(session, 1, NOW)
        empty = await get_player_stats(session, 3, NOW)

    assert stats.total_sec == 8 * 3600
    assert stats.week_sec == 3 * 3600
    assert stats.month_sec == 3 * 3600
    assert stats.sessions_count == 3
    assert stats.online_server is None
    assert stats.last_server == "Vanilla+"
    assert stats.last_seen_at == NOW - timedelta(hours=2)
    assert stats.favorite_server == "NorthGrid Modded (AoA)"
    assert stats.week_rank == 1 and stats.week_players == 2

    text = get_minecraft_stats_screen("Player1", stats).text
    assert "За 7 дней: <b>3 ч</b>" in text
    assert "Место в топе за 7 дней: <b>#1</b> из 2" in text
    assert "ещё не заходили" in get_minecraft_stats_screen("Player3", empty).text


def test_format_duration():
    assert format_duration(30) == "меньше минуты"
    assert format_duration(45 * 60) == "45 мин"
    assert format_duration(2 * 3600) == "2 ч"
    assert format_duration(3725) == "1 ч 2 мин"


# --------------------------------------------------------------------------
# Friend online notifications
# --------------------------------------------------------------------------
@pytest.mark.asyncio
async def test_friend_online_notifications(factory, monkeypatch):
    from core.lifespan import runtime

    bot = SimpleNamespace(send_message=AsyncMock())
    monkeypatch.setattr(runtime, "bot", bot)
    monkeypatch.setattr(minecraft_notify, "SEND_DELAY_SEC", 0)
    monkeypatch.setattr(settings, "MC_SERVER_API_SECRET", "s3")

    await _seed_players(factory, 3)
    async with factory() as session:
        session.add_all([
            MinecraftFriendship(user_id=1, friend_id=2),
            MinecraftFriendship(user_id=2, friend_id=1),
            MinecraftFriendship(user_id=3, friend_id=2),
            MinecraftNotificationPrefs(user_id=1, friend_online=True, server_restart=True),
            # Player 3 keeps the default (friend notifications off).
        ])
        await session.commit()

    async def override():
        async with factory() as session:
            yield session

    app.dependency_overrides[get_db_session] = override
    try:
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
            for _ in range(2):  # second join is within the 30-min cooldown
                res = await ac.post(
                    "/api/server/events",
                    json={"event": "player_join", "server_id": "northgrid-vanilla",
                          "player": {"uuid": "uuid-2", "name": "Player2", "telegram_id": 2}},
                    headers={"Authorization": "Bearer s3"},
                )
                assert res.status_code == 200
                await asyncio.gather(*list(minecraft_notify._background_tasks))
    finally:
        app.dependency_overrides.clear()

    assert bot.send_message.await_count == 1
    kwargs = bot.send_message.await_args.kwargs
    assert kwargs["chat_id"] == 1
    assert "Player2" in kwargs["text"] and "NorthGrid Vanilla+" in kwargs["text"]


# --------------------------------------------------------------------------
# Bot handlers
# --------------------------------------------------------------------------
@pytest.fixture
def bot_env(factory, monkeypatch):
    monkeypatch.setattr(settings, "ADMIN_CHAT_ID", ADMIN_CHAT)
    bot = SimpleNamespace(
        send_message=AsyncMock(return_value=SimpleNamespace(message_id=555)),
        edit_message_text=AsyncMock(),
        edit_message_reply_markup=AsyncMock(),
        delete_message=AsyncMock(),
    )
    nav = MagicMock()
    nav.register_screen_renderer = MagicMock()
    nav.render = AsyncMock()
    nav.get_anchor_id = AsyncMock(return_value=None)
    core = CoreContext(
        bot=bot,
        dp=MagicMock(),
        redis=None,
        db_session_factory=factory,
        event_bus=MagicMock(),
        navigator=nav,
        settings=Settings(_env_file=None),
        logger=MagicMock(),
    )
    router = setup_minecraft_routes(core)
    handlers = {h.callback.__name__: h.callback for h in router.message.handlers}
    handlers.update({h.callback.__name__: h.callback for h in router.callback_query.handlers})
    return SimpleNamespace(bot=bot, nav=nav, h=handlers, factory=factory)


def _msg(user_id, text, chat_id=None, username="user"):
    m = MagicMock()
    m.from_user = SimpleNamespace(id=user_id, username=username)
    m.chat = SimpleNamespace(id=chat_id or user_id)
    m.text = text
    m.delete = AsyncMock()
    m.answer = AsyncMock()
    return m


def _cb(user_id, data, chat_id=None, message_id=900, username="user"):
    c = MagicMock()
    c.from_user = SimpleNamespace(id=user_id, username=username)
    c.data = data
    c.message = MagicMock(chat=SimpleNamespace(id=chat_id or user_id), message_id=message_id, html_text="card")
    c.message.edit_text = AsyncMock()
    c.answer = AsyncMock()
    return c


def _admin_cards(bot):
    return [c.kwargs for c in bot.send_message.await_args_list if c.kwargs.get("chat_id") == ADMIN_CHAT]


@pytest.mark.asyncio
async def test_request_with_reason_reject_with_reason_and_reapply(bot_env):
    env = bot_env
    async with env.factory() as session:
        session.add(User(telegram_id=500, username="head", role="head_admin", roles=["head_admin"]))
        await session.commit()

    # 1. Manual registration: nickname step asks for a reason instead of sending the card.
    state = DummyState({"full_name": "Petr Petrov", "phone": "+77009998877", "is_phone_shared": False, "prompt_msg_id": 900})
    async with env.factory() as session:
        await env.h["mc_reg_nickname"](_msg(42, "PetrCraft", username="petr"), state, session)
    assert state.state == MinecraftRegSG.reason
    assert _admin_cards(env.bot) == []
    assert "Шаг 4/4" in env.bot.edit_message_text.await_args.kwargs["text"]

    # 2. Reason -> stored on the request, card with the reason goes to the admin chat.
    async with env.factory() as session:
        await env.h["mc_reg_reason"](_msg(42, "SE-2405, узнал от друга", username="petr"), state, session)
    assert state.state is None
    cards = _admin_cards(env.bot)
    assert len(cards) == 1 and "SE-2405, узнал от друга" in cards[0]["text"]
    buttons = [b.callback_data for row in cards[0]["reply_markup"].inline_keyboard for b in row]
    assert buttons == ["mc_wl:approve_user:42", "mc_wl:reject_user:42", "mc_wl:reject_reason:42"]
    async with env.factory() as session:
        rows = (await session.execute(select(MinecraftServerAccess).where(MinecraftServerAccess.user_id == 42))).scalars().all()
    assert len(rows) == 2 and all(r.status == "pending" and r.request_reason == "SE-2405, узнал от друга" for r in rows)

    # 3. Admin presses "reject with reason" in the admin chat, then replies with the reason.
    admin_state = DummyState()
    async with env.factory() as session:
        await env.h["cb_mc_server_wl_decision"](
            _cb(500, "mc_wl:reject_reason:42", chat_id=ADMIN_CHAT, message_id=777, username="head"), session, admin_state
        )
    assert admin_state.state == MinecraftAdminSG.reject_reason
    async with env.factory() as session:
        await env.h["mc_admin_reject_reason"](
            _msg(500, "Нет в списках студентов", chat_id=ADMIN_CHAT, username="head"), admin_state, session
        )
    env.bot.edit_message_reply_markup.assert_awaited_once_with(chat_id=ADMIN_CHAT, message_id=777, reply_markup=None)
    player_dm = [c.kwargs for c in env.bot.send_message.await_args_list if c.kwargs.get("chat_id") == 42][-1]
    assert "Нет в списках студентов" in player_dm["text"] and "24 ч" in player_dm["text"]
    async with env.factory() as session:
        rows = (await session.execute(select(MinecraftServerAccess).where(MinecraftServerAccess.user_id == 42))).scalars().all()
    assert all(r.status == "rejected" and r.review_comment == "Нет в списках студентов" and r.reviewed_at for r in rows)

    # 4. Home screen shows the rejection; re-applying is blocked for 24 h.
    async with env.factory() as session:
        await env.h["cb_minecraft_home"](_cb(42, "nav:minecraft"), session, DummyState())
    home = env.nav.render.await_args.kwargs["screen"]
    assert "отклонена" in home.text and "Нет в списках студентов" in home.text and "24 ч" in home.text
    assert "mc:reapply" not in [b.callback_data for row in home.reply_markup.inline_keyboard for b in row]
    blocked = _cb(42, "mc:reapply")
    async with env.factory() as session:
        await env.h["cb_mc_reapply"](blocked, DummyState(), session)
    blocked.answer.assert_awaited_once()
    assert blocked.answer.await_args.kwargs.get("show_alert") is True

    # 5. A day later the player re-applies with a new reason.
    async with env.factory() as session:
        for r in (await session.execute(select(MinecraftServerAccess))).scalars().all():
            r.reviewed_at = datetime.now(timezone.utc) - timedelta(hours=25)
        await session.commit()
        await env.h["cb_minecraft_home"](_cb(42, "nav:minecraft"), session, DummyState())
    home = env.nav.render.await_args.kwargs["screen"]
    assert "mc:reapply" in [b.callback_data for row in home.reply_markup.inline_keyboard for b in row]

    reapply_state = DummyState()
    async with env.factory() as session:
        await env.h["cb_mc_reapply"](_cb(42, "mc:reapply"), reapply_state, session)
    assert reapply_state.state == MinecraftRegSG.reason and reapply_state.data["reapply"] is True
    async with env.factory() as session:
        await env.h["mc_reg_reason"](_msg(42, "Теперь я в списках", username="petr"), reapply_state, session)
    assert "Повторная заявка" in _admin_cards(env.bot)[-1]["text"]
    async with env.factory() as session:
        rows = (await session.execute(select(MinecraftServerAccess).where(MinecraftServerAccess.user_id == 42))).scalars().all()
    assert all(r.status == "pending" and r.review_comment is None and r.reviewed_at is None for r in rows)


@pytest.mark.asyncio
async def test_reason_skip_and_plain_staff_cannot_review(bot_env):
    env = bot_env
    async with env.factory() as session:
        session.add(User(telegram_id=600, username="smm", role="staff", roles=["smm"]))
        await session.commit()

    state = DummyState({"full_name": "Ivan Ivanov", "phone": "+77001234567", "is_phone_shared": False})
    async with env.factory() as session:
        await env.h["mc_reg_nickname"](_msg(43, "IvanCraft"), state, session)
        await env.h["cb_mc_reason_skip"](_cb(43, "mc:reason:skip"), state, session)
    assert "не указано" in _admin_cards(env.bot)[-1]["text"]

    # A plain staff member in a private chat cannot decide.
    cb = _cb(600, "mc_wl:approve_user:43", chat_id=600, username="smm")
    async with env.factory() as session:
        await env.h["cb_mc_server_wl_decision"](cb, session, DummyState())
    cb.answer.assert_awaited_once_with("⛔ Недостаточно прав для этого действия", show_alert=True)


@pytest.mark.asyncio
async def test_notify_settings_toggle_and_stats_handlers(bot_env):
    env = bot_env
    async with env.factory() as session:
        session.add(User(telegram_id=44, username="pl", minecraft_nickname="Pl44", role="student"))
        await session.commit()

    async with env.factory() as session:
        await env.h["cb_mc_notify"](_cb(44, "mc:notify"), session)
    screen = env.nav.render.await_args.kwargs["screen"]
    assert "✅ Перезапуски серверов" in str(screen.reply_markup) and "⬜ Друг зашёл в игру" in str(screen.reply_markup)

    async with env.factory() as session:
        await env.h["cb_mc_notify"](_cb(44, "mc:notify:toggle:friend_online"), session)
        await env.h["cb_mc_notify"](_cb(44, "mc:notify:toggle:server_restart"), session)
    async with env.factory() as session:
        prefs = (await session.execute(select(MinecraftNotificationPrefs))).scalar_one()
    assert prefs.friend_online is True and prefs.server_restart is False

    async with env.factory() as session:
        await env.h["cb_mc_stats"](_cb(44, "mc:stats"), session)
        assert "Pl44" in env.nav.render.await_args.kwargs["screen"].text
        await env.h["cb_mc_top"](_cb(44, "mc:top:bogus"), session)
        assert "7 дней" in env.nav.render.await_args.kwargs["screen"].text
