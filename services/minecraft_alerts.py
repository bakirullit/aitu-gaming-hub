"""Alerts about Minecraft servers for the admin chat.

Checked once a minute by the monitor loop:
* down    — no heartbeat for more than 2 minutes, unless a planned stop/restart is in progress;
* tps     — TPS below 15 for three snapshots (minutes) in a row;
* backup  — the last successful backup is older than 26 hours (only for servers that report backups).
A firing alert is repeated at most every 30 minutes; when the condition clears a recovery message is sent.
A failed backup reported by the server is sent immediately (also limited to once per 30 minutes).
"""
from __future__ import annotations

import html
import logging
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Optional

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from common.config import settings
from common.models.minecraft import MinecraftServer
from common.models.minecraft_stats import MinecraftBackup, MinecraftServerMetric
from services.mc_cache import cache_delete, cache_get, cache_set, cache_set_nx
from services.minecraft_stats_service import ensure_utc, get_stopping_reason

logger = logging.getLogger("services.minecraft_alerts")

DOWN_AFTER_SEC = 120
WATCH_SERVERS_SEEN_WITHIN = timedelta(hours=24)
TPS_THRESHOLD = 15.0
TPS_BAD_SNAPSHOTS = 3
BACKUP_MAX_AGE = timedelta(hours=26)
REPEAT_SUPPRESS_SEC = 30 * 60
ACTIVE_TTL_SEC = 7 * 24 * 3600
ALERT_KINDS = ("down", "tps", "backup")
ALERT_TITLES = {
    "down": "Сервер не отвечает",
    "tps": "Низкий TPS",
    "backup": "Нет свежего бэкапа",
    "backup_failed": "Бэкап завершился ошибкой",
}


def _active_key(server_id: str, kind: str) -> str:
    return f"mc:alert:{server_id}:{kind}:active"


def _repeat_key(server_id: str, kind: str) -> str:
    return f"mc:alert:{server_id}:{kind}:repeat"


async def get_alert_chat_id() -> Optional[int]:
    if settings.ADMIN_CHAT_ID:
        return settings.ADMIN_CHAT_ID
    if settings.ADMINISTRATION_CHAT_ID:
        return settings.ADMINISTRATION_CHAT_ID
    from web.api.minecraft import get_mc_chat_configs

    return (await get_mc_chat_configs()).get("staff_chat_id")


async def send_admin_alert(text: str) -> bool:
    from core.lifespan import runtime

    chat_id = await get_alert_chat_id()
    if not chat_id or runtime.bot is None:
        logger.warning("Minecraft alert not sent (no admin chat or bot): %s", text)
        return False
    try:
        await runtime.bot.send_message(chat_id=chat_id, text=text, parse_mode="HTML")
        return True
    except Exception as exc:
        logger.warning("Failed to send Minecraft alert: %s", exc)
        return False


@dataclass
class Condition:
    firing: bool
    detail: str = ""
    # False when there is not enough data to decide (keep the current state, send nothing).
    known: bool = True


async def _check_down(srv: MinecraftServer, now: datetime) -> Condition:
    last_seen = ensure_utc(srv.last_seen_at)
    if last_seen is None:
        return Condition(False, known=False)
    silent = (now - last_seen).total_seconds()
    if silent <= DOWN_AFTER_SEC:
        return Condition(False)
    if await get_stopping_reason(srv.server_id):
        return Condition(False, known=False)
    minutes = int(silent // 60)
    return Condition(True, f"Нет heartbeat уже {minutes} мин (последний: {last_seen:%d.%m %H:%M} UTC).")


async def _check_tps(session: AsyncSession, srv: MinecraftServer, now: datetime) -> Condition:
    rows = (
        await session.execute(
            select(MinecraftServerMetric.tps)
            .where(
                MinecraftServerMetric.server_id == srv.server_id,
                MinecraftServerMetric.created_at >= now - timedelta(minutes=TPS_BAD_SNAPSHOTS + 2),
            )
            .order_by(MinecraftServerMetric.created_at.desc())
            .limit(TPS_BAD_SNAPSHOTS)
        )
    ).scalars().all()
    values = [v for v in rows if v is not None]
    if not values:
        return Condition(False, known=False)
    if len(values) == TPS_BAD_SNAPSHOTS and all(v < TPS_THRESHOLD for v in values):
        return Condition(True, f"TPS ниже {TPS_THRESHOLD:g} уже {TPS_BAD_SNAPSHOTS} мин подряд (сейчас {values[0]:.1f}).")
    if values[0] >= TPS_THRESHOLD:
        return Condition(False, f"TPS {values[0]:.1f}")
    return Condition(False, known=False)


async def _check_backup(session: AsyncSession, srv: MinecraftServer, now: datetime) -> Condition:
    reported = (
        await session.execute(
            select(func.count(MinecraftBackup.id)).where(MinecraftBackup.server_id == srv.server_id)
        )
    ).scalar_one()
    if not reported:
        return Condition(False, known=False)
    last_ok = (
        await session.execute(
            select(func.max(MinecraftBackup.created_at)).where(
                MinecraftBackup.server_id == srv.server_id, MinecraftBackup.status == "success"
            )
        )
    ).scalar_one_or_none()
    last_ok = ensure_utc(last_ok)
    if last_ok is not None and now - last_ok <= BACKUP_MAX_AGE:
        return Condition(False)
    since = f"последний успешный: {last_ok:%d.%m %H:%M} UTC" if last_ok else "успешных бэкапов ещё не было"
    return Condition(True, f"Нет успешного бэкапа больше {int(BACKUP_MAX_AGE.total_seconds() // 3600)} ч ({since}).")


def _firing_text(kind: str, server_name: str, detail: str, repeat: bool) -> str:
    prefix = "🔁 Всё ещё" if repeat else "🚨"
    return f"{prefix} <b>{ALERT_TITLES[kind]}: {html.escape(server_name)}</b>\n{html.escape(detail)}"


def _recovery_text(kind: str, server_name: str, detail: str) -> str:
    text = f"✅ <b>Восстановлено: {html.escape(server_name)}</b> — {ALERT_TITLES[kind].lower()} больше не актуально."
    if detail:
        text += f"\n{html.escape(detail)}"
    return text


async def _apply(server_id: str, server_name: str, kind: str, cond: Condition, sent: list[str]) -> None:
    active = await cache_get(_active_key(server_id, kind))
    if cond.firing:
        if await cache_set_nx(_repeat_key(server_id, kind), "1", ex=REPEAT_SUPPRESS_SEC):
            text = _firing_text(kind, server_name, cond.detail, repeat=bool(active))
            await send_admin_alert(text)
            sent.append(text)
        await cache_set(_active_key(server_id, kind), cond.detail or "1", ex=ACTIVE_TTL_SEC)
    elif active and cond.known:
        await cache_delete(_active_key(server_id, kind), _repeat_key(server_id, kind))
        text = _recovery_text(kind, server_name, cond.detail)
        await send_admin_alert(text)
        sent.append(text)


async def run_alert_checks(session: AsyncSession, now: datetime) -> list[str]:
    """Evaluates every watched server; returns the texts that were sent (for logs and tests)."""
    servers = (
        await session.execute(
            select(MinecraftServer).where(MinecraftServer.last_seen_at >= now - WATCH_SERVERS_SEEN_WITHIN)
        )
    ).scalars().all()
    sent: list[str] = []
    for srv in servers:
        name = srv.name or srv.server_id
        down = await _check_down(srv, now)
        await _apply(srv.server_id, name, "down", down, sent)
        if not down.firing:
            await _apply(srv.server_id, name, "tps", await _check_tps(session, srv, now), sent)
        await _apply(srv.server_id, name, "backup", await _check_backup(session, srv, now), sent)
    return sent


async def alert_backup_failed(server_id: str, server_name: str, message: Optional[str]) -> bool:
    if not await cache_set_nx(_repeat_key(server_id, "backup_failed"), "1", ex=REPEAT_SUPPRESS_SEC):
        return False
    detail = message or "Сервер сообщил об ошибке без подробностей."
    return await send_admin_alert(_firing_text("backup_failed", server_name, detail, repeat=False))


async def get_active_alerts(server_ids: list[str]) -> list[dict]:
    alerts = []
    for sid in server_ids:
        for kind in ALERT_KINDS:
            detail = await cache_get(_active_key(sid, kind))
            if detail:
                alerts.append({"server_id": sid, "kind": kind, "title": ALERT_TITLES[kind], "detail": detail})
    return alerts
