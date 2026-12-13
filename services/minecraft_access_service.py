import asyncio
import html
import json
import logging
import re
import uuid
from datetime import datetime, timedelta, timezone
from typing import Any, Optional

from fastapi import HTTPException, status
from sqlalchemy import func, or_, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from common.config import settings
from common.models.minecraft import (
    MinecraftServer,
    MinecraftServerAccess,
    MinecraftSession,
    MinecraftWhitelist,
    offline_player_uuid,
)
from common.models.user import User
from core.lifespan import runtime
from services.minecraft_mod_client import push_ban, push_kick, push_unban, push_whitelist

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


async def queue_mc_kick(
    session: AsyncSession,
    redis,
    nickname: Optional[str],
    uuid_str: Optional[str],
    reason: str,
    server_slug: Optional[str] = None,
) -> None:
    if redis is None or (not nickname and not uuid_str):
        return

    if server_slug:
        slugs = [server_slug]
    else:
        slug_set = set(settings.NORTHGRID_SERVERS.keys()) | {"northgrid-vanilla", "northgrid-modded", "aitu-mc-1"}
        try:
            db_slugs = (await session.execute(select(MinecraftServer.server_id))).scalars().all()
            slug_set.update(s for s in db_slugs if s)
        except Exception:
            pass
        slugs = sorted(slug_set)

    payload = json.dumps({
        "nickname": nickname,
        "uuid": uuid_str,
        "reason": reason,
    })
    for slug in slugs:
        key = f"mc:pending_kicks:{slug}"
        try:
            await redis.rpush(key, payload)
            await redis.expire(key, 300)
        except Exception as exc:
            logger.warning("Failed to queue kick for %s on %s: %s", nickname or uuid_str, slug, exc)


async def pop_mc_kicks(redis, server_id: str) -> list[dict[str, Any]]:
    if redis is None or not server_id:
        return []
    key = f"mc:pending_kicks:{server_id}"
    try:
        raw_items = await redis.lrange(key, 0, -1)
        if not raw_items:
            return []
        await redis.delete(key)
    except Exception as exc:
        logger.warning("Failed to pop pending kicks for %s: %s", server_id, exc)
        return []

    kicks: list[dict[str, Any]] = []
    for raw in raw_items:
        try:
            if isinstance(raw, bytes):
                raw = raw.decode("utf-8")
            item = json.loads(raw)
            if isinstance(item, dict):
                kicks.append(item)
        except Exception:
            continue
    return kicks


async def notify_user_banned(user: User) -> None:
    if runtime.bot is None:
        return
    until_txt = (
        f"до {user.banned_until.strftime('%d.%m.%Y %H:%M UTC')}"
        if user.banned_until is not None
        else "Навсегда"
    )
    reason_txt = html.escape(user.ban_reason or "Нарушение правил сервера")
    text = (
        "🔨 <b>Вы заблокированы на серверах Minecraft</b>\n\n"
        f"• <b>Срок:</b> <code>{until_txt}</code>\n"
        f"• <b>Причина:</b> {reason_txt}\n\n"
        "Доступ к игровым серверам ограничен."
    )
    try:
        await runtime.bot.send_message(
            chat_id=user.telegram_id,
            text=text,
            parse_mode="HTML",
        )
    except Exception as exc:
        logger.warning("Failed to send ban DM to %s: %s", user.telegram_id, exc)


async def invalidate_mc_sessions(
    session: AsyncSession,
    redis,
    telegram_id: int,
    mc_nickname: Optional[str] = None,
    server_slug: Optional[str] = None,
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

        slugs = [server_slug] if server_slug else list(set(settings.NORTHGRID_SERVERS.keys()) | {"northgrid-vanilla", "northgrid-modded"})
        nicks: set[str] = set()
        if mc_nickname and mc_nickname.strip():
            nicks.add(mc_nickname.strip().lower())
        try:
            acc_rows = (
                await session.execute(
                    select(MinecraftServerAccess.server_slug, MinecraftServerAccess.mc_nickname).where(
                        MinecraftServerAccess.user_id == telegram_id
                    )
                )
            ).all()
            for acc_slug, acc_nick in acc_rows:
                if acc_nick and (not server_slug or acc_slug == server_slug):
                    keys.append(f"mc:session:{acc_slug}:{acc_nick.lower()}")
                    keys.append(f"mc:pending_2fa:{acc_slug}:{acc_nick.lower()}")
                    keys.append(f"mc:2fa_lock:{acc_slug}:{acc_nick.lower()}")
        except Exception:
            pass
        for nick_l in nicks:
            for slug in slugs:
                keys.append(f"mc:session:{slug}:{nick_l}")
                keys.append(f"mc:pending_2fa:{slug}:{nick_l}")
                keys.append(f"mc:2fa_lock:{slug}:{nick_l}")

        try:
            if keys:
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
    redis=None,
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

    if not enabled:
        await invalidate_mc_sessions(session, redis, telegram_id, mc_nickname=effective_nick)

    await session.commit()
    await session.refresh(user)

    if not enabled:
        kick_reason = "Ваш доступ к серверу (вайтлист) был отозван администратором."
        await queue_mc_kick(
            session=session,
            redis=redis,
            nickname=effective_nick,
            uuid_str=user.mc_uuid or generate_mc_uuid(telegram_id),
            reason=kick_reason,
        )

    sync_msg = None
    if sync_mod:
        ok, msg = await push_whitelist(
            telegram_id=telegram_id,
            uuid_str=generate_mc_uuid(telegram_id),
            mc_nickname=effective_nick,
            whitelisted=enabled,
        )
        if not enabled:
            await push_kick(
                telegram_id=telegram_id,
                uuid_str=generate_mc_uuid(telegram_id),
                reason="Ваш доступ к серверу (вайтлист) был отозван администратором.",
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
) -> tuple[User, Optional[str]]:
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

    await invalidate_mc_sessions(session, redis, telegram_id, mc_nickname=user.minecraft_nickname)
    await session.commit()
    await session.refresh(user)

    ban_kick_reason = format_ban_message(user)
    acc_rows = (
        await session.execute(
            select(MinecraftServerAccess.server_slug, MinecraftServerAccess.mc_nickname).where(
                MinecraftServerAccess.user_id == telegram_id
            )
        )
    ).all()
    seen_targets: set[tuple[Optional[str], str]] = set()
    covered_nicks: set[str] = set()
    for acc_slug, acc_nick in acc_rows:
        if acc_nick:
            seen_targets.add((acc_slug, acc_nick))
            covered_nicks.add(acc_nick.lower())
    if user.minecraft_nickname and user.minecraft_nickname.lower() not in covered_nicks:
        seen_targets.add((None, user.minecraft_nickname))
    if not seen_targets:
        seen_targets.add((None, ""))

    for target_slug, target_nick in seen_targets:
        await queue_mc_kick(
            session=session,
            redis=redis,
            nickname=target_nick or None,
            uuid_str=user.mc_uuid or generate_mc_uuid(telegram_id),
            reason=ban_kick_reason,
            server_slug=target_slug,
        )

    from services.audit_service import log_audit_event

    until_txt = user.banned_until.strftime("%d.%m.%Y %H:%M UTC") if user.banned_until else "навсегда"
    await log_audit_event(
        session=session,
        category="admin",
        summary=f"🔨 Бан MC: {user.minecraft_nickname or telegram_id} (#{telegram_id}, {until_txt}) — {clean_reason}",
        actor_tg_id=telegram_id,
        mc_nickname=user.minecraft_nickname,
        commit=True,
    )

    await notify_user_banned(user)

    ok, msg = await push_ban(
        telegram_id=telegram_id,
        uuid_str=generate_mc_uuid(telegram_id),
        mc_nickname=user.minecraft_nickname,
        reason=clean_reason,
        banned_until=user.banned_until.isoformat() if user.banned_until else None,
    )
    sync_msg = msg if ok else f"Mod API unavailable: {msg}"
    return user, sync_msg


async def unban_player(session: AsyncSession, telegram_id: int) -> tuple[User, Optional[str]]:
    user = (await session.execute(select(User).where(User.telegram_id == telegram_id))).scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Пользователь не найден")

    user.is_banned = False
    user.ban_reason = None
    user.banned_until = None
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
