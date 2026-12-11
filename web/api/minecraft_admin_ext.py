"""Minecraft admin panel: player card, kick / message, monitoring (charts, backups, alerts)."""
from __future__ import annotations

from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field
from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from common.models.audit import AuditLog
from common.models.minecraft import MinecraftServer, MinecraftServerAccess, MinecraftWhitelist
from common.models.minecraft_stats import MinecraftBackup, MinecraftPlaySession
from common.models.user import User
from services.audit_service import log_audit_event
from services.minecraft_access_service import generate_mc_uuid, is_ban_active
from services.minecraft_admin_service import (
    CHART_RANGES,
    describe_mod_result,
    extract_ip,
    get_metric_series,
    mask_ip,
    present_text,
)
from services.minecraft_alerts import BACKUP_MAX_AGE, get_active_alerts
from services.minecraft_mod_client import push_kick, push_message
from services.minecraft_player_stats import get_player_stats, server_names
from services.minecraft_stats_service import ensure_utc, utcnow
from web.api.dependencies import get_current_admin, get_db_session

minecraft_admin_ext_router = APIRouter(prefix="/minecraft", tags=["Admin Minecraft"])

PLAYER_HISTORY_LIMIT = 50
PLAYER_SESSIONS_LIMIT = 20


def _iso(dt) -> Optional[str]:
    dt = ensure_utc(dt)
    return dt.isoformat() if dt else None


def _admin_tag(admin: User) -> str:
    return f"@{admin.username}" if admin.username else (admin.first_name or str(admin.telegram_id))


def _audit_item(row: AuditLog, can_view_ips: bool) -> dict:
    ip = extract_ip(row.summary)
    return {
        "id": row.id,
        "at": _iso(row.created_at),
        "category": row.category,
        "summary": present_text(row.summary, can_view_ips),
        "ip": (ip if can_view_ips else mask_ip(ip)) if ip else None,
        "actor": row.actor_name or (f"ID {row.actor_tg_id}" if row.actor_tg_id else "Система"),
    }


async def _get_user(session: AsyncSession, telegram_id: int) -> User:
    user = (await session.execute(select(User).where(User.telegram_id == telegram_id))).scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=404, detail="Пользователь не найден")
    return user


@minecraft_admin_ext_router.get("/players/{telegram_id}/details")
async def get_player_details(
    telegram_id: int,
    session: AsyncSession = Depends(get_db_session),
    admin: User = Depends(get_current_admin),
):
    """Everything about one player: access, ban, playtime, sessions, logins (IPs), moderation and nick history.

    Full IP addresses are shown only to head admins and admins; other admin roles get masked ones.
    """
    user = await _get_user(session, telegram_id)
    can_view_ips = admin.can_view_ips
    now = utcnow()
    names = await server_names(session)

    access_rows = (
        await session.execute(
            select(MinecraftServerAccess)
            .where(MinecraftServerAccess.user_id == telegram_id)
            .order_by(MinecraftServerAccess.server_slug)
        )
    ).scalars().all()
    legacy_wl = (
        await session.execute(select(MinecraftWhitelist).where(MinecraftWhitelist.user_id == telegram_id))
    ).scalars().first()

    sessions = (
        await session.execute(
            select(MinecraftPlaySession)
            .where(MinecraftPlaySession.user_id == telegram_id)
            .order_by(MinecraftPlaySession.started_at.desc())
            .limit(PLAYER_SESSIONS_LIMIT)
        )
    ).scalars().all()
    online = next((s for s in sessions if s.ended_at is None), None)

    nicknames = {n.lower() for n in [user.minecraft_nickname, *(a.mc_nickname for a in access_rows)] if n}
    if legacy_wl and legacy_wl.nickname:
        nicknames.add(legacy_wl.nickname.lower())
    login_filter = [AuditLog.actor_tg_id == telegram_id, AuditLog.target_tg_id == telegram_id]
    if nicknames:
        login_filter.append(func.lower(AuditLog.mc_nickname).in_(list(nicknames)))
    logins = (
        await session.execute(
            select(AuditLog)
            .where(AuditLog.category == "auth", or_(*login_filter))
            .order_by(AuditLog.created_at.desc(), AuditLog.id.desc())
            .limit(PLAYER_HISTORY_LIMIT)
        )
    ).scalars().all()
    moderation = (
        await session.execute(
            select(AuditLog)
            .where(
                AuditLog.target_tg_id == telegram_id,
                AuditLog.category.in_(["ban", "moderation", "whitelist"]),
            )
            .order_by(AuditLog.created_at.desc(), AuditLog.id.desc())
            .limit(PLAYER_HISTORY_LIMIT)
        )
    ).scalars().all()
    nick_history = (
        await session.execute(
            select(AuditLog)
            .where(
                AuditLog.category == "nickname",
                or_(AuditLog.actor_tg_id == telegram_id, AuditLog.target_tg_id == telegram_id),
            )
            .order_by(AuditLog.created_at.desc(), AuditLog.id.desc())
            .limit(PLAYER_HISTORY_LIMIT)
        )
    ).scalars().all()

    stats = await get_player_stats(session, telegram_id, now)
    banned = await is_ban_active(user, session)
    unique_ips = sorted({ip for ip in (extract_ip(r.summary) for r in logins) if ip})

    return {
        "can_view_ips": can_view_ips,
        "user": {
            "telegram_id": user.telegram_id,
            "username": user.username,
            "full_name": user.full_name,
            "academic_group": user.academic_group,
            "mc_nickname": user.minecraft_nickname,
            "mc_uuid": user.mc_uuid or generate_mc_uuid(user.telegram_id),
            "is_whitelisted": bool(user.is_whitelisted),
            "registered_at": _iso(user.created_at),
        },
        "ban": {
            "active": banned,
            "reason": user.ban_reason if banned else None,
            "until": _iso(user.banned_until) if banned else None,
        },
        "online": {
            "server_id": online.server_id,
            "server_name": names.get(online.server_id, online.server_id),
            "since": _iso(online.started_at),
        } if online else None,
        "stats": {
            "total_sec": stats.total_sec,
            "week_sec": stats.week_sec,
            "month_sec": stats.month_sec,
            "sessions_count": stats.sessions_count,
            "last_seen_at": _iso(stats.last_seen_at),
            "last_server": stats.last_server,
            "favorite_server": stats.favorite_server,
            "week_rank": stats.week_rank,
            "week_players": stats.week_players,
        },
        "access": [
            {
                "server_id": a.server_slug,
                "server_name": names.get(a.server_slug, a.server_slug),
                "status": a.status,
                "platform": a.platform,
                "mc_nickname": a.mc_nickname,
                "request_reason": a.request_reason,
                "review_comment": a.review_comment,
                "reviewed_at": _iso(a.reviewed_at),
                "reviewed_by": a.reviewed_by,
                "requested_at": _iso(a.created_at),
            }
            for a in access_rows
        ],
        "sessions": [
            {
                "server_id": s.server_id,
                "server_name": names.get(s.server_id, s.server_id),
                "started_at": _iso(s.started_at),
                "ended_at": _iso(s.ended_at),
                "duration_sec": s.duration_sec
                if s.ended_at is not None
                else int((now - ensure_utc(s.started_at)).total_seconds()),
                "end_reason": s.end_reason,
            }
            for s in sessions
        ],
        "ips": [ip if can_view_ips else mask_ip(ip) for ip in unique_ips],
        "logins": [_audit_item(r, can_view_ips) for r in logins],
        "moderation": [_audit_item(r, can_view_ips) for r in moderation],
        "nicknames": [_audit_item(r, can_view_ips) for r in nick_history],
    }


class KickRequest(BaseModel):
    reason: Optional[str] = Field(None, max_length=200)


class MessageRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=256)


@minecraft_admin_ext_router.post("/players/{telegram_id}/kick")
async def admin_kick_player(
    telegram_id: int,
    payload: KickRequest,
    session: AsyncSession = Depends(get_db_session),
    admin: User = Depends(get_current_admin),
):
    user = await _get_user(session, telegram_id)
    reason = (payload.reason or "").strip() or "Кик администратором"
    ok, msg = await push_kick(telegram_id, user.mc_uuid or generate_mc_uuid(telegram_id), reason)
    await log_audit_event(
        session=session,
        category="moderation",
        summary=f"👢 Кик игрока #{telegram_id} ({user.minecraft_nickname or '—'}): {reason}"
        + ("" if ok else f" — не доставлен ({msg})"),
        actor_tg_id=admin.telegram_id,
        actor_name=_admin_tag(admin),
        mc_nickname=user.minecraft_nickname,
        target_tg_id=telegram_id,
        commit=True,
    )
    return {"delivered": ok, "detail": describe_mod_result(ok, msg)}


@minecraft_admin_ext_router.post("/players/{telegram_id}/message")
async def admin_message_player(
    telegram_id: int,
    payload: MessageRequest,
    session: AsyncSession = Depends(get_db_session),
    admin: User = Depends(get_current_admin),
):
    user = await _get_user(session, telegram_id)
    text = payload.message.strip()
    if not text:
        raise HTTPException(status_code=422, detail="Пустое сообщение")
    ok, msg = await push_message(
        telegram_id,
        user.mc_uuid or generate_mc_uuid(telegram_id),
        user.minecraft_nickname,
        text,
        sender=f"Админ {_admin_tag(admin)}",
    )
    await log_audit_event(
        session=session,
        category="moderation",
        summary=f"💬 Сообщение игроку #{telegram_id} ({user.minecraft_nickname or '—'}): {text}"
        + ("" if ok else f" — не доставлено ({msg})"),
        actor_tg_id=admin.telegram_id,
        actor_name=_admin_tag(admin),
        mc_nickname=user.minecraft_nickname,
        target_tg_id=telegram_id,
        commit=True,
    )
    return {"delivered": ok, "detail": describe_mod_result(ok, msg)}


@minecraft_admin_ext_router.get("/monitoring")
async def get_minecraft_monitoring(
    server_id: str = Query(..., min_length=1, max_length=64),
    range: str = Query("24h", pattern="^(24h|7d)$"),
    session: AsyncSession = Depends(get_db_session),
    admin: User = Depends(get_current_admin),
):
    """TPS / MSPT / online chart data, recent backups and active alerts for one server."""
    now = utcnow()
    series = await get_metric_series(session, server_id, range, now)

    backups = (
        await session.execute(
            select(MinecraftBackup)
            .where(MinecraftBackup.server_id == server_id)
            .order_by(MinecraftBackup.created_at.desc())
            .limit(20)
        )
    ).scalars().all()
    last_ok = next((b for b in backups if b.status == "success"), None)
    if last_ok is None:
        last_ok_at = (
            await session.execute(
                select(func.max(MinecraftBackup.created_at)).where(
                    MinecraftBackup.server_id == server_id, MinecraftBackup.status == "success"
                )
            )
        ).scalar_one_or_none()
    else:
        last_ok_at = last_ok.created_at
    last_ok_at = ensure_utc(last_ok_at)

    known = list((await session.execute(select(MinecraftServer.server_id))).scalars().all())
    return {
        **series,
        "ranges": list(CHART_RANGES),
        "backups": [
            {
                "at": _iso(b.created_at),
                "status": b.status,
                "size_mb": b.size_mb,
                "message": b.message,
            }
            for b in backups
        ],
        "backup_status": {
            "reported": bool(backups),
            "last_success_at": _iso(last_ok_at),
            "stale": bool(backups) and (last_ok_at is None or now - last_ok_at > BACKUP_MAX_AGE),
            "max_age_hours": int(BACKUP_MAX_AGE.total_seconds() // 3600),
        },
        "alerts": await get_active_alerts(sorted(set(known) | {server_id})),
    }
