"""Read side of play sessions: per-player statistics and leaderboards."""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import Literal, Optional

from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from common.config import settings
from common.models.minecraft import MinecraftServer
from common.models.minecraft_stats import MinecraftPlaySession
from common.models.user import User
from services.minecraft_stats_service import ensure_utc

Period = Literal["week", "month", "all"]
PERIOD_DAYS: dict[str, Optional[int]] = {"week": 7, "month": 30, "all": None}
PERIOD_LABELS: dict[str, str] = {"week": "7 дней", "month": "30 дней", "all": "всё время"}


def period_start(period: str, now: datetime) -> Optional[datetime]:
    days = PERIOD_DAYS.get(period)
    return now - timedelta(days=days) if days else None


def _clipped_seconds(started: datetime, ended: Optional[datetime], since: Optional[datetime], now: datetime) -> int:
    start = ensure_utc(started)
    end = ensure_utc(ended) or now
    if since is not None and start < since:
        start = since
    return max(0, int((min(end, now) - start).total_seconds()))


async def playtime_by_user(session: AsyncSession, since: Optional[datetime], now: datetime) -> dict[int, int]:
    """Seconds played per hub user since ``since`` (None = all time), open sessions counted up to now."""
    totals: dict[int, int] = {}

    if since is None:
        closed = await session.execute(
            select(MinecraftPlaySession.user_id, func.sum(MinecraftPlaySession.duration_sec))
            .where(MinecraftPlaySession.user_id.is_not(None), MinecraftPlaySession.ended_at.is_not(None))
            .group_by(MinecraftPlaySession.user_id)
        )
        for user_id, seconds in closed.all():
            totals[user_id] = int(seconds or 0)
        open_filter = MinecraftPlaySession.ended_at.is_(None)
    else:
        open_filter = or_(MinecraftPlaySession.ended_at.is_(None), MinecraftPlaySession.ended_at >= since)

    rows = await session.execute(
        select(MinecraftPlaySession.user_id, MinecraftPlaySession.started_at, MinecraftPlaySession.ended_at).where(
            MinecraftPlaySession.user_id.is_not(None), open_filter
        )
    )
    for user_id, started, ended in rows.all():
        totals[user_id] = totals.get(user_id, 0) + _clipped_seconds(started, ended, since, now)
    return {uid: sec for uid, sec in totals.items() if sec > 0}


@dataclass
class LeaderboardEntry:
    rank: int
    user_id: int
    seconds: int
    name: str


@dataclass
class Leaderboard:
    period: str
    entries: list[LeaderboardEntry] = field(default_factory=list)
    me: Optional[LeaderboardEntry] = None
    total_players: int = 0


def _display_name(user: Optional[User], fallback_id: int) -> str:
    if user is None:
        return f"Игрок #{fallback_id}"
    return user.minecraft_nickname or (f"@{user.username}" if user.username else None) or user.first_name or f"Игрок #{fallback_id}"


async def get_leaderboard(
    session: AsyncSession, period: str, now: datetime, viewer_id: Optional[int] = None, limit: int = 10
) -> Leaderboard:
    totals = await playtime_by_user(session, period_start(period, now), now)
    ranked = sorted(totals.items(), key=lambda kv: (-kv[1], kv[0]))
    board = Leaderboard(period=period, total_players=len(ranked))

    wanted = [uid for uid, _ in ranked[:limit]]
    if viewer_id is not None and viewer_id in totals and viewer_id not in wanted:
        wanted.append(viewer_id)
    users = {
        u.telegram_id: u
        for u in (await session.execute(select(User).where(User.telegram_id.in_(wanted)))).scalars().all()
    } if wanted else {}

    for idx, (uid, seconds) in enumerate(ranked, start=1):
        if idx <= limit:
            entry = LeaderboardEntry(idx, uid, seconds, _display_name(users.get(uid), uid))
            board.entries.append(entry)
            if uid == viewer_id:
                board.me = entry
        elif uid == viewer_id:
            board.me = LeaderboardEntry(idx, uid, seconds, _display_name(users.get(uid), uid))
            break
    return board


async def server_names(session: AsyncSession) -> dict[str, str]:
    names = {sid: cfg.get("name", sid) for sid, cfg in settings.NORTHGRID_SERVERS.items()}
    for srv in (await session.execute(select(MinecraftServer))).scalars().all():
        names[srv.server_id] = srv.name or srv.server_id
    return names


@dataclass
class PlayerStats:
    total_sec: int = 0
    week_sec: int = 0
    month_sec: int = 0
    sessions_count: int = 0
    online_server: Optional[str] = None
    last_seen_at: Optional[datetime] = None
    last_server: Optional[str] = None
    favorite_server: Optional[str] = None
    week_rank: Optional[int] = None
    week_players: int = 0


async def get_player_stats(session: AsyncSession, user_id: int, now: datetime) -> PlayerStats:
    rows = (
        await session.execute(
            select(MinecraftPlaySession)
            .where(MinecraftPlaySession.user_id == user_id)
            .order_by(MinecraftPlaySession.started_at.desc())
        )
    ).scalars().all()
    stats = PlayerStats(sessions_count=len(rows))
    if not rows:
        return stats

    names = await server_names(session)
    week_since, month_since = period_start("week", now), period_start("month", now)
    per_server: dict[str, int] = {}
    for play in rows:
        total = _clipped_seconds(play.started_at, play.ended_at, None, now)
        stats.total_sec += total
        per_server[play.server_id] = per_server.get(play.server_id, 0) + total
        if play.ended_at is None or ensure_utc(play.ended_at) >= week_since:
            stats.week_sec += _clipped_seconds(play.started_at, play.ended_at, week_since, now)
        if play.ended_at is None or ensure_utc(play.ended_at) >= month_since:
            stats.month_sec += _clipped_seconds(play.started_at, play.ended_at, month_since, now)
        if play.ended_at is None and stats.online_server is None:
            stats.online_server = names.get(play.server_id, play.server_id)

    finished = [p for p in rows if p.ended_at is not None]
    if finished:
        last = max(finished, key=lambda p: ensure_utc(p.ended_at))
        stats.last_seen_at = ensure_utc(last.ended_at)
        stats.last_server = names.get(last.server_id, last.server_id)
    if per_server:
        fav = max(per_server.items(), key=lambda kv: kv[1])[0]
        stats.favorite_server = names.get(fav, fav)

    board = await get_leaderboard(session, "week", now, viewer_id=user_id, limit=0)
    stats.week_players = board.total_players
    stats.week_rank = board.me.rank if board.me else None
    return stats


def format_duration(seconds: int) -> str:
    seconds = max(0, int(seconds))
    if seconds < 60:
        return "меньше минуты"
    hours, rem = divmod(seconds, 3600)
    minutes = rem // 60
    if hours and minutes:
        return f"{hours} ч {minutes} мин"
    if hours:
        return f"{hours} ч"
    return f"{minutes} мин"
