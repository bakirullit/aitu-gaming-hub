"""Play-session tracking and server telemetry history for Minecraft servers.

Sessions are tracked in one of two modes per server:

* push mode: the server plugin/mod sends ``player_join`` / ``player_quit`` to
  ``POST /api/server/events``. Precise; enabled automatically for a server the first
  time such an event arrives (flag ``mc:push_events:{server_id}`` in Redis).
* heartbeat mode (fallback): sessions are derived from the difference between
  consecutive ``POST /api/server/heartbeat`` player lists.

In both modes sessions left open by a crash are closed when the heartbeat stops for
longer than HEARTBEAT_GAP_SEC (background monitor, application start, or the next
heartbeat after the gap).
"""
from __future__ import annotations

import json
import logging
from datetime import datetime, timedelta, timezone
from typing import Iterable, Optional

from sqlalchemy import delete, func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from common.models.minecraft import MinecraftServer, MinecraftServerAccess, MinecraftWhitelist
from common.models.minecraft_stats import MinecraftPlaySession, MinecraftServerMetric
from common.models.user import User
from services.mc_cache import cache_delete, cache_get, cache_set

logger = logging.getLogger("services.minecraft_stats")

HEARTBEAT_GAP_SEC = 180
PUSH_MODE_TTL_SEC = 30 * 86400
DEFAULT_STOP_GRACE_SEC = 300
METRICS_RETENTION_DAYS = 7


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


def ensure_utc(dt: Optional[datetime]) -> Optional[datetime]:
    """SQLite returns naive datetimes; treat them as UTC."""
    if dt is None:
        return None
    return dt.replace(tzinfo=timezone.utc) if dt.tzinfo is None else dt.astimezone(timezone.utc)


# --------------------------------------------------------------------------
# Redis flags
# --------------------------------------------------------------------------
def push_mode_key(server_id: str) -> str:
    return f"mc:push_events:{server_id}"


def stopping_key(server_id: str) -> str:
    return f"mc:server:{server_id}:stopping"


async def is_push_mode(server_id: str) -> bool:
    return await cache_get(push_mode_key(server_id)) is not None


async def mark_push_mode(server_id: str) -> None:
    await cache_set(push_mode_key(server_id), "1", ex=PUSH_MODE_TTL_SEC)


async def set_stopping(server_id: str, reason: str, grace_sec: int) -> None:
    await cache_set(stopping_key(server_id), reason, ex=max(int(grace_sec), 1))


async def clear_stopping(server_id: str) -> None:
    await cache_delete(stopping_key(server_id))


async def get_stopping_reason(server_id: str) -> Optional[str]:
    """Returns 'restart' / 'stop' while a planned shutdown is in progress, else None."""
    return await cache_get(stopping_key(server_id))


# --------------------------------------------------------------------------
# Sessions
# --------------------------------------------------------------------------
def _clean_nick(nickname: Optional[str]) -> Optional[str]:
    nick = (nickname or "").strip()
    return nick[:32] or None


async def resolve_player_user_id(
    session: AsyncSession,
    player_uuid: str,
    nickname: Optional[str],
    telegram_id: Optional[int] = None,
) -> Optional[int]:
    """Best-effort mapping of an in-game player to a hub user."""
    if telegram_id:
        found = (await session.execute(select(User.telegram_id).where(User.telegram_id == int(telegram_id)))).scalar_one_or_none()
        if found:
            return found

    if player_uuid:
        found = (
            await session.execute(select(User.telegram_id).where(User.mc_uuid == player_uuid).limit(1))
        ).scalar_one_or_none()
        if found:
            return found

    nick = _clean_nick(nickname)
    if not nick:
        return None
    nick_lower = nick.lower()
    bare = nick_lower.lstrip(".")  # Bedrock players are prefixed with "."

    found = (
        await session.execute(
            select(User.telegram_id).where(func.lower(User.minecraft_nickname).in_({nick_lower, bare})).limit(1)
        )
    ).scalar_one_or_none()
    if found:
        return found

    found = (
        await session.execute(
            select(MinecraftServerAccess.user_id)
            .where(func.lower(MinecraftServerAccess.mc_nickname).in_({nick_lower, bare}))
            .limit(1)
        )
    ).scalar_one_or_none()
    if found:
        return found

    return (
        await session.execute(
            select(MinecraftWhitelist.user_id).where(func.lower(MinecraftWhitelist.nickname) == bare).limit(1)
        )
    ).scalar_one_or_none()


async def get_open_sessions(session: AsyncSession, server_id: str) -> list[MinecraftPlaySession]:
    stmt = select(MinecraftPlaySession).where(
        MinecraftPlaySession.server_id == server_id,
        MinecraftPlaySession.ended_at.is_(None),
    )
    return list((await session.execute(stmt)).scalars().all())


def close_session(play: MinecraftPlaySession, ended_at: datetime, reason: str) -> None:
    started = ensure_utc(play.started_at) or ended_at
    ended = max(ensure_utc(ended_at), started)
    play.ended_at = ended
    play.duration_sec = int((ended - started).total_seconds())
    play.end_reason = reason[:32]


async def open_session(
    session: AsyncSession,
    server_id: str,
    player_uuid: str,
    nickname: Optional[str],
    source: str,
    started_at: datetime,
    telegram_id: Optional[int] = None,
) -> MinecraftPlaySession:
    user_id = await resolve_player_user_id(session, player_uuid, nickname, telegram_id)
    play = MinecraftPlaySession(
        server_id=server_id,
        player_uuid=player_uuid[:36],
        mc_nickname=_clean_nick(nickname),
        user_id=user_id,
        started_at=started_at,
        source=source,
    )
    session.add(play)
    return play


async def close_open_sessions(
    session: AsyncSession,
    server_id: str,
    ended_at: datetime,
    reason: str,
    player_uuid: Optional[str] = None,
) -> int:
    """Closes open sessions on a server (optionally of one player). Does not commit."""
    closed = 0
    for play in await get_open_sessions(session, server_id):
        if player_uuid is not None and play.player_uuid != player_uuid:
            continue
        close_session(play, ended_at, reason)
        closed += 1
    return closed


async def handle_player_join(
    session: AsyncSession,
    server_id: str,
    player_uuid: str,
    nickname: Optional[str],
    at: datetime,
    telegram_id: Optional[int] = None,
) -> MinecraftPlaySession:
    # A join without a quit (lost packet, crash) must not leave two open sessions.
    await close_open_sessions(session, server_id, at, "rejoin", player_uuid=player_uuid)
    return await open_session(session, server_id, player_uuid, nickname, "event", at, telegram_id)


async def handle_player_quit(session: AsyncSession, server_id: str, player_uuid: str, at: datetime) -> int:
    return await close_open_sessions(session, server_id, at, "quit", player_uuid=player_uuid)


async def sync_sessions_from_heartbeat(
    session: AsyncSession,
    server_id: str,
    players: Iterable[dict],
    at: datetime,
) -> tuple[list[MinecraftPlaySession], int]:
    """Heartbeat-mode diff. ``players`` items need ``uuid`` and optionally ``name``/``mc_nickname``/``telegram_id``.

    Returns (opened sessions, number closed). Does not commit.
    """
    current: dict[str, dict] = {}
    for p in players:
        uuid_val = str(p.get("uuid") or "").strip()
        if uuid_val:
            current[uuid_val] = p

    open_by_uuid: dict[str, MinecraftPlaySession] = {}
    closed = 0
    for play in await get_open_sessions(session, server_id):
        if play.player_uuid in current and play.player_uuid not in open_by_uuid:
            open_by_uuid[play.player_uuid] = play
        else:
            close_session(play, at, "quit")
            closed += 1

    opened: list[MinecraftPlaySession] = []
    for uuid_val, p in current.items():
        if uuid_val in open_by_uuid:
            continue
        play = await open_session(
            session,
            server_id,
            uuid_val,
            p.get("mc_nickname") or p.get("name"),
            "heartbeat",
            at,
            p.get("telegram_id"),
        )
        opened.append(play)
    return opened, closed


async def close_stale_sessions(session: AsyncSession, now: datetime, reason: str = "heartbeat_gap") -> int:
    """Closes open sessions on servers that stopped sending heartbeats. Commits if anything changed.

    The end time is the server's last heartbeat: the best estimate of when players left.
    """
    server_ids = (
        await session.execute(
            select(MinecraftPlaySession.server_id).where(MinecraftPlaySession.ended_at.is_(None)).distinct()
        )
    ).scalars().all()
    if not server_ids:
        return 0

    servers = {
        srv.server_id: srv
        for srv in (
            await session.execute(select(MinecraftServer).where(MinecraftServer.server_id.in_(server_ids)))
        ).scalars().all()
    }

    closed = 0
    threshold = now - timedelta(seconds=HEARTBEAT_GAP_SEC)
    for server_id in server_ids:
        srv = servers.get(server_id)
        last_seen = ensure_utc(srv.last_seen_at) if srv else None
        if last_seen is not None and last_seen >= threshold:
            continue
        closed += await close_open_sessions(session, server_id, last_seen or now, reason)

    if closed:
        await session.commit()
        logger.info("Closed %s stale Minecraft play sessions (%s)", closed, reason)
    return closed


# --------------------------------------------------------------------------
# Telemetry history
# --------------------------------------------------------------------------
async def record_metrics_snapshot(session: AsyncSession, now: datetime) -> int:
    """Stores one telemetry point per known server (offline servers get online_count=0, tps=None)."""
    since = now - timedelta(days=METRICS_RETENTION_DAYS)
    servers = (
        await session.execute(
            select(MinecraftServer).where(
                or_(MinecraftServer.last_seen_at.is_(None), MinecraftServer.last_seen_at >= since)
            )
        )
    ).scalars().all()

    written = 0
    for srv in servers:
        live = None
        raw = await cache_get(f"mc:server:{srv.server_id}:live")
        if raw:
            try:
                live = json.loads(raw)
            except ValueError:
                live = None
        session.add(
            MinecraftServerMetric(
                server_id=srv.server_id,
                created_at=now,
                tps=live.get("tps") if live else None,
                mspt=live.get("mspt") if live else None,
                online_count=int(live.get("online_count") or 0) if live else 0,
                max_players=int(live.get("max_players") or srv.max_players or 0) if live else int(srv.max_players or 0),
            )
        )
        written += 1
    if written:
        await session.commit()
    return written


async def prune_old_metrics(session: AsyncSession, now: datetime) -> int:
    cutoff = now - timedelta(days=METRICS_RETENTION_DAYS)
    result = await session.execute(delete(MinecraftServerMetric).where(MinecraftServerMetric.created_at < cutoff))
    await session.commit()
    return int(result.rowcount or 0)
