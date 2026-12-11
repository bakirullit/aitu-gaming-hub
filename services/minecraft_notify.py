"""Telegram DM notifications about Minecraft server state (restarts, back online)."""
from __future__ import annotations

import asyncio
import html
import logging
from typing import Iterable, Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from common.config import settings
from common.models.minecraft import MinecraftServer, MinecraftServerAccess, MinecraftWhitelist
from common.models.minecraft_stats import MinecraftNotificationPrefs
from common.models.user import User
from services.mc_cache import cache_set_nx

logger = logging.getLogger("services.minecraft_notify")

# Telegram allows ~30 messages/s per bot; stay well below it.
SEND_DELAY_SEC = 0.05

_background_tasks: set[asyncio.Task] = set()


async def get_server_display(session: AsyncSession, server_id: str) -> tuple[str, Optional[str]]:
    """Returns (name, public_address) for a server id."""
    srv = (
        await session.execute(select(MinecraftServer).where(MinecraftServer.server_id == server_id))
    ).scalar_one_or_none()
    if srv:
        return srv.name or server_id, srv.public_address
    preset = settings.NORTHGRID_SERVERS.get(server_id) or {}
    return preset.get("name") or server_id, preset.get("address")


async def get_restart_subscribers(session: AsyncSession) -> list[int]:
    """Players with Minecraft access, minus those who turned restart notifications off,
    plus anyone who explicitly turned them on."""
    players: set[int] = set()
    players.update(
        (await session.execute(select(User.telegram_id).where(User.is_whitelisted.is_(True)))).scalars().all()
    )
    players.update(
        (
            await session.execute(select(MinecraftWhitelist.user_id).where(MinecraftWhitelist.is_active.is_(True)))
        ).scalars().all()
    )
    players.update(
        (
            await session.execute(
                select(MinecraftServerAccess.user_id).where(MinecraftServerAccess.status == "approved")
            )
        ).scalars().all()
    )

    prefs = (await session.execute(select(MinecraftNotificationPrefs))).scalars().all()
    opted_out = {p.user_id for p in prefs if not p.server_restart}
    opted_in = {p.user_id for p in prefs if p.server_restart}
    return sorted((players - opted_out) | opted_in)


async def _send_to_users(user_ids: list[int], text: str) -> int:
    from core.lifespan import runtime

    bot = runtime.bot
    if bot is None:
        return 0
    sent = 0
    for uid in user_ids:
        try:
            await bot.send_message(chat_id=uid, text=text, parse_mode="HTML", disable_web_page_preview=True)
            sent += 1
        except Exception as exc:  # blocked bot, deleted account, flood limit...
            logger.debug("Minecraft notification to %s failed: %s", uid, exc)
        await asyncio.sleep(SEND_DELAY_SEC)
    logger.info("Minecraft notification delivered to %s/%s users", sent, len(user_ids))
    return sent


def send_in_background(user_ids: Iterable[int], text: str) -> Optional[asyncio.Task]:
    """Sends DMs without blocking the HTTP request that triggered them."""
    ids = list(user_ids)
    if not ids:
        return None
    task = asyncio.create_task(_send_to_users(ids, text))
    _background_tasks.add(task)
    task.add_done_callback(_background_tasks.discard)
    return task


def build_stopping_text(server_name: str, reason: str, grace_sec: int) -> str:
    name = html.escape(server_name)
    if reason == "restart":
        minutes = max(1, round(grace_sec / 60))
        return (
            f"🔄 <b>Сервер {name} перезапускается</b>\n\n"
            f"Ожидаемое время простоя: около {minutes} мин. Мы напишем, когда он снова будет онлайн."
        )
    return f"⛔ <b>Сервер {name} остановлен</b>\n\nМы напишем, когда он снова будет онлайн."


def build_started_text(server_name: str, address: Optional[str]) -> str:
    text = f"✅ <b>Сервер {html.escape(server_name)} снова онлайн!</b>"
    if address:
        text += f"\n\nАдрес: <code>{html.escape(address)}</code>"
    return text


async def notify_server_stopping(
    session: AsyncSession, server_id: str, reason: str, grace_sec: int
) -> Optional[asyncio.Task]:
    # Plugins may repeat the event; notify once per shutdown window.
    if not await cache_set_nx(f"mc:notify:stopping:{server_id}", reason, ex=max(grace_sec, 60)):
        return None
    name, _ = await get_server_display(session, server_id)
    recipients = await get_restart_subscribers(session)
    return send_in_background(recipients, build_stopping_text(name, reason, grace_sec))


async def notify_server_started(session: AsyncSession, server_id: str) -> Optional[asyncio.Task]:
    if not await cache_set_nx(f"mc:notify:started:{server_id}", "1", ex=120):
        return None
    name, address = await get_server_display(session, server_id)
    recipients = await get_restart_subscribers(session)
    return send_in_background(recipients, build_started_text(name, address))
