import asyncio
import json
import logging
import re
import uuid
from datetime import datetime, timedelta, timezone
from typing import Any, Optional

from fastapi import HTTPException, status
from sqlalchemy import func, or_, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from common.models.minecraft import (
    MinecraftServer,
    MinecraftServerAccess,
    MinecraftSession,
    MinecraftWhitelist,
    offline_player_uuid,
)
from common.models.user import User
from services.minecraft_mod_client import push_ban, push_unban, push_whitelist

logger = logging.getLogger("services.minecraft_access")

MC_NICK_REGEX = re.compile(r"^[a-zA-Z0-9_]{3,16}$")
MC_UUID_NAMESPACE = uuid.UUID("6ba7b810-9dad-11d1-80b4-00c04fd430c8")


def generate_mc_uuid(telegram_id: int) -> str:
    return str(uuid.uuid5(MC_UUID_NAMESPACE, f"tg:{telegram_id}"))


def validate_mc_nickname(nickname: str) -> str:
    clean = (nickname or "").strip()
    if not MC_NICK_REGEX.match(clean):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Никнейм должен содержать от 3 до 16 символов (латиница, цифры, _).",
        )
    return clean


def _ensure_utc(dt: Optional[datetime]) -> Optional[datetime]:
    if dt is None:
        return None
    if dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt


async def is_ban_active(user: User, session: Optional[AsyncSession] = None) -> bool:
    if not getattr(user, "is_banned", False):
        return False

    banned_until = _ensure_utc(getattr(user, "banned_until", None))
    if banned_until is not None and banned_until <= datetime.now(timezone.utc):
        user.is_banned = False
        user.ban_reason = None
        user.banned_until = None
        if session is not None:
            await session.commit()
        return False

    return True


def format_ban_message(user: User) -> str:
    reason = user.ban_reason or "Нарушение правил сервера"
    banned_until = _ensure_utc(user.banned_until)
    if banned_until is not None:
        return f"Аккаунт заблокирован до {banned_until.strftime('%d.%m.%Y %H:%M UTC')}. Причина: {reason}"
    return f"Аккаунт заблокирован навсегда. Причина: {reason}"


def is_whitelist_active(user: User, wl: Optional[MinecraftWhitelist] = None) -> bool:
    expires_at = getattr(user, "whitelist_expires_at", None)
    if expires_at is not None:
        if expires_at.tzinfo is None:
            expires_at = expires_at.replace(tzinfo=timezone.utc)
        if expires_at <= datetime.now(timezone.utc):
            return False
    return bool(getattr(user, "is_whitelisted", False) or (wl and wl.is_active))


async def check_mc_access(
    user: User,
    wl: Optional[MinecraftWhitelist],
    session: AsyncSession,
) -> tuple[bool, Optional[str]]:
    if await is_ban_active(user, session):
        return False, format_ban_message(user)

    if not is_whitelist_active(user, wl):
        expires_at = getattr(user, "whitelist_expires_at", None)
        if expires_at is not None:
            if expires_at.tzinfo is None:
                expires_at = expires_at.replace(tzinfo=timezone.utc)
            if expires_at <= datetime.now(timezone.utc):
                return False, "Срок действия вайтлиста истёк"
        return False, "Аккаунт не добавлен в вайтлист сервера"

    return True, None


async def resolve_user(session: AsyncSession, identifier: str) -> Optional[User]:
    raw = (identifier or "").strip()
    if not raw:
        return None

    if raw.isdigit():
        stmt = select(User).where(User.telegram_id == int(raw))
        user = (await session.execute(stmt)).scalar_one_or_none()
        if user:
            return user

    clean = raw.lstrip("@").lower()
    stmt = select(User).where(
        or_(
            func.lower(User.username) == clean,
            func.lower(User.minecraft_nickname) == clean,
        )
    )
    return (await session.execute(stmt)).scalars().first()


async def invalidate_mc_sessions(
    session: AsyncSession,
    redis,
    telegram_id: int,
) -> None:
    stmt = select(MinecraftSession.session_token).where(
        MinecraftSession.user_id == telegram_id,
        MinecraftSession.is_active == True,
    )
    tokens = list((await session.execute(stmt)).scalars().all())

    await session.execute(
        update(MinecraftSession)
        .where(MinecraftSession.user_id == telegram_id, MinecraftSession.is_active == True)
        .values(is_active=False)
    )

    if redis is not None:
        keys = [f"mc:user_session:{telegram_id}"]
        for tok in tokens:
            keys.append(f"mc:session:{tok}")
        try:
            await redis.delete(*keys)
        except Exception as exc:
            logger.warning("Failed to clear Redis sessions for %s: %s", telegram_id, exc)


async def derive_unique_mc_nickname(
    session: AsyncSession,
    username: str | None,
    telegram_id: int,
) -> str | None:
    if not username or not username.strip():
        return None
    base = re.sub(r"[^A-Za-z0-9_]", "_", username.strip().lstrip("@"))[:16]
    if not base:
        return None
    if len(base) < 3:
        base = base.ljust(3, "_")

    candidate = base
    dup = (
        await session.execute(
            select(User.telegram_id).where(
                func.lower(User.minecraft_nickname) == candidate.lower(),
                User.telegram_id != telegram_id,
            )
        )
    ).scalar_one_or_none()
    if dup is not None:
        suffix = f"_{str(telegram_id)[-4:]}"
        candidate = f"{base[: 16 - len(suffix)]}{suffix}"
    return candidate


async def set_mc_nickname(
    session: AsyncSession,
    redis,
    telegram_id: int,
    new_nickname: str,
) -> User:
    clean_nick = validate_mc_nickname(new_nickname)

    user = (await session.execute(select(User).where(User.telegram_id == telegram_id))).scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Пользователь не найден")

    dup_user = (
        await session.execute(
            select(User).where(
                func.lower(User.minecraft_nickname) == clean_nick.lower(),
                User.telegram_id != telegram_id,
            )
        )
    ).scalar_one_or_none()
    if dup_user:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=f"Никнейм '{clean_nick}' уже занят")

    dup_wl = (
        await session.execute(
            select(MinecraftWhitelist).where(
                func.lower(MinecraftWhitelist.nickname) == clean_nick.lower(),
                MinecraftWhitelist.user_id != telegram_id,
            )
        )
    ).scalar_one_or_none()
    if dup_wl:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=f"Никнейм '{clean_nick}' уже занят")

    dup_acc = (
        await session.execute(
            select(MinecraftServerAccess).where(
                func.lower(MinecraftServerAccess.mc_nickname) == clean_nick.lower(),
                MinecraftServerAccess.user_id != telegram_id,
            )
        )
    ).scalars().first()
    if dup_acc:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=f"Никнейм '{clean_nick}' уже занят")

    old_nick = user.minecraft_nickname
    if not user.mc_uuid:
        user.mc_uuid = offline_player_uuid(old_nick or clean_nick)
    user.minecraft_nickname = clean_nick

    from services.audit_service import log_audit_event

    await log_audit_event(
        session=session,
        category="nickname",
        summary=f"✏️ Смена ника: {old_nick or '—'} → {clean_nick} (#{telegram_id}, UUID: {user.mc_uuid})",
        actor_tg_id=telegram_id,
        actor_name=user.full_name or (f"@{user.username}" if user.username else str(telegram_id)),
        mc_nickname=clean_nick,
    )

    acc_rows = (
        await session.execute(select(MinecraftServerAccess).where(MinecraftServerAccess.user_id == telegram_id))
    ).scalars().all()
    for acc in acc_rows:
        acc.mc_nickname = f".{clean_nick}" if acc.platform == "bedrock" else clean_nick

    wl = (
        await session.execute(select(MinecraftWhitelist).where(MinecraftWhitelist.user_id == telegram_id))
    ).scalar_one_or_none()
    if wl:
        wl.nickname = clean_nick

    await session.execute(
        update(MinecraftSession)
        .where(MinecraftSession.user_id == telegram_id, MinecraftSession.is_active == True)
        .values(minecraft_nickname=clean_nick)
    )
    await session.commit()
    await session.refresh(user)

    if redis is not None:
        try:
            tok = await redis.get(f"mc:user_session:{telegram_id}")
            if tok:
                raw_sess = await redis.get(f"mc:session:{tok}")
                if raw_sess:
                    sess_data = json.loads(raw_sess)
                    sess_data["minecraft_nickname"] = clean_nick
                    await redis.set(f"mc:session:{tok}", json.dumps(sess_data), ex=86400 * 30)
        except Exception as exc:
            logger.debug("Redis nickname sync skipped: %s", exc)

    return user


async def set_whitelist_status(
    session: AsyncSession,
    telegram_id: int,
    enabled: bool,
    sync_mod: bool = True,
) -> tuple[User, Optional[str]]:
    user = (await session.execute(select(User).where(User.telegram_id == telegram_id))).scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Пользователь не найден")

    user.is_whitelisted = enabled
    wl = (
        await session.execute(select(MinecraftWhitelist).where(MinecraftWhitelist.user_id == telegram_id))
    ).scalar_one_or_none()

    effective_nick = user.minecraft_nickname or (wl.nickname if wl else None)
    if enabled:
        if wl:
            wl.is_active = True
            if user.minecraft_nickname:
                wl.nickname = user.minecraft_nickname
        elif effective_nick:
            session.add(MinecraftWhitelist(user_id=telegram_id, nickname=effective_nick, is_active=True))
    elif wl:
        wl.is_active = False

    await session.commit()
    await session.refresh(user)

    sync_msg = None
    if sync_mod:
        ok, msg = await push_whitelist(
            telegram_id=telegram_id,
            uuid_str=generate_mc_uuid(telegram_id),
            mc_nickname=effective_nick,
            whitelisted=enabled,
        )
        sync_msg = msg if ok else f"Mod API unavailable: {msg}"

    return user, sync_msg


async def grant_whitelist_to_verified_users(
    session: AsyncSession,
    days: int = 30,
) -> tuple[int, datetime]:
    now = datetime.now(timezone.utc)
    target_expiry = now + timedelta(days=days)

    users = list(
        (
            await session.execute(
                select(User).where(
                    User.is_verified == True,
                    User.is_banned == False,
                )
            )
        )
        .scalars()
        .all()
    )

    if not users:
        return 0, target_expiry

    user_ids = [u.telegram_id for u in users]
    existing_wls = {
        wl.user_id: wl
        for wl in (
            await session.execute(
                select(MinecraftWhitelist).where(MinecraftWhitelist.user_id.in_(user_ids))
            )
        )
        .scalars()
        .all()
    }
    existing_accs = {
        (acc.user_id, acc.server_slug): acc
        for acc in (
            await session.execute(
                select(MinecraftServerAccess).where(MinecraftServerAccess.user_id.in_(user_ids))
            )
        )
        .scalars()
        .all()
    }

    sync_targets: list[tuple[int, Optional[str]]] = []
    for user in users:
        user.is_whitelisted = True
        user.whitelist_expires_at = target_expiry

        wl = existing_wls.get(user.telegram_id)
        effective_nick = user.minecraft_nickname or (wl.nickname if wl else None)
        if effective_nick and not user.mc_uuid:
            user.mc_uuid = offline_player_uuid(effective_nick)
        if wl:
            wl.is_active = True
            if user.minecraft_nickname:
                wl.nickname = user.minecraft_nickname
        elif effective_nick:
            session.add(
                MinecraftWhitelist(
                    user_id=user.telegram_id,
                    nickname=effective_nick,
                    is_active=True,
                )
            )
        for slug in ("northgrid-vanilla", "northgrid-modded"):
            acc = existing_accs.get((user.telegram_id, slug))
            if acc:
                acc.status = "approved"
                if effective_nick:
                    acc.mc_nickname = f".{effective_nick.lstrip('.')}" if acc.platform == "bedrock" else effective_nick
            elif effective_nick:
                session.add(
                    MinecraftServerAccess(
                        user_id=user.telegram_id,
                        server_slug=slug,
                        platform="java",
                        mc_nickname=effective_nick,
                        status="approved",
                    )
                )
        sync_targets.append((user.telegram_id, effective_nick))

    await session.commit()

    await asyncio.gather(
        *(
            push_whitelist(
                telegram_id=tid,
                uuid_str=generate_mc_uuid(tid),
                mc_nickname=nick,
                whitelisted=True,
            )
            for tid, nick in sync_targets
        ),
        return_exceptions=True,
    )

    return len(users), target_expiry


async def ban_player(
    session: AsyncSession,
    redis,
    telegram_id: int,
    reason: Optional[str] = None,
    duration_minutes: Optional[int] = None,
    actor_tg_id: Optional[int] = None,
    actor_name: Optional[str] = None,
) -> tuple[User, Optional[str]]:
    from services.audit_service import log_audit_event

    user = (await session.execute(select(User).where(User.telegram_id == telegram_id))).scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Пользователь не найден")

    clean_reason = (reason or "Нарушение правил").strip()[:255]
    user.is_banned = True
    user.ban_reason = clean_reason
    user.banned_until = (
        datetime.now(timezone.utc) + timedelta(minutes=duration_minutes)
        if duration_minutes and duration_minutes > 0
        else None
    )

    await invalidate_mc_sessions(session, redis, telegram_id)
    until_txt = user.banned_until.strftime("%d.%m.%Y %H:%M UTC") if user.banned_until else "навсегда"
    await log_audit_event(
        session=session,
        category="ban",
        summary=f"🔨 Бан игрока #{telegram_id} ({user.minecraft_nickname or '—'}) до {until_txt}. Причина: {clean_reason}",
        actor_tg_id=actor_tg_id,
        actor_name=actor_name,
        mc_nickname=user.minecraft_nickname,
        target_tg_id=telegram_id,
    )
    await session.commit()
    await session.refresh(user)

    ok, msg = await push_ban(
        telegram_id=telegram_id,
        uuid_str=generate_mc_uuid(telegram_id),
        mc_nickname=user.minecraft_nickname,
        reason=clean_reason,
        banned_until=user.banned_until.isoformat() if user.banned_until else None,
    )
    sync_msg = msg if ok else f"Mod API unavailable: {msg}"
    return user, sync_msg


async def unban_player(
    session: AsyncSession,
    telegram_id: int,
    actor_tg_id: Optional[int] = None,
    actor_name: Optional[str] = None,
    expired: bool = False,
) -> tuple[User, Optional[str]]:
    from services.audit_service import log_audit_event

    user = (await session.execute(select(User).where(User.telegram_id == telegram_id))).scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Пользователь не найден")

    user.is_banned = False
    user.ban_reason = None
    user.banned_until = None
    await log_audit_event(
        session=session,
        category="ban",
        summary=(
            f"⏱ Временный бан истёк: игрок #{telegram_id} ({user.minecraft_nickname or '—'})"
            if expired
            else f"✅ Разбан игрока #{telegram_id} ({user.minecraft_nickname or '—'})"
        ),
        actor_tg_id=actor_tg_id,
        actor_name=actor_name,
        mc_nickname=user.minecraft_nickname,
        target_tg_id=telegram_id,
    )
    await session.commit()
    await session.refresh(user)

    ok, msg = await push_unban(
        telegram_id=telegram_id,
        uuid_str=generate_mc_uuid(telegram_id),
    )
    sync_msg = msg if ok else f"Mod API unavailable: {msg}"
    return user, sync_msg


async def get_live_server_state(
    session: AsyncSession,
    cache_getter,
) -> tuple[bool, Optional[dict[str, Any]], set[int], set[str]]:
    server_ids = list((await session.execute(select(MinecraftServer.server_id))).scalars().all())
    if "aitu-mc-1" not in server_ids:
        server_ids.append("aitu-mc-1")

    any_online = False
    primary_live: Optional[dict[str, Any]] = None
    online_tg_ids: set[int] = set()
    online_uuids: set[str] = set()

    for sid in server_ids:
        raw = await cache_getter(f"mc:server:{sid}:live")
        if not raw:
            continue
        try:
            data = json.loads(raw)
        except Exception:
            continue
        if data.get("online", True) is False:
            continue
        any_online = True
        if primary_live is None:
            primary_live = data
        for p in data.get("players", []) or []:
            if not isinstance(p, dict):
                continue
            if p.get("telegram_id") is not None:
                try:
                    online_tg_ids.add(int(p["telegram_id"]))
                except (TypeError, ValueError):
                    pass
            if p.get("uuid"):
                online_uuids.add(str(p["uuid"]).lower())

    return any_online, primary_live, online_tg_ids, online_uuids
