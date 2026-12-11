import asyncio
import hmac
import json
import logging
import re
import secrets
import time
import uuid
from datetime import datetime, timezone
from typing import Optional

from fastapi import APIRouter, Depends, Header, HTTPException, Query, Request, status
from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from common.config import settings
from common.dtos.minecraft import (
    MinecraftFriendActionPayload,
    MinecraftFriendItem,
    MinecraftFriendRequestItem,
    MinecraftFriendRequestsResponse,
    MinecraftFriendSendRequestPayload,
    MinecraftFriendsListResponse,
    MinecraftRequestCodePayload,
    MinecraftRequestCodeResponse,
    MinecraftServerHeartbeatPayload,
    MinecraftServerInfoResponse,
    MinecraftServerEventPayload,
    MinecraftServerRegisterPayload,
    MinecraftServerUnregisterPayload,
    MinecraftStatusResponse,
    MinecraftTokenVerifyPayload,
    MinecraftTokenVerifyResponse,
    MinecraftVerifyPayload,
    MinecraftVerifyResponse,
)
from common.models.minecraft import (
    MinecraftFriendRequest,
    MinecraftFriendship,
    MinecraftServer,
    MinecraftServerAccess,
    MinecraftSession,
    MinecraftWhitelist,
    offline_player_uuid,
)
from common.models.minecraft_stats import MinecraftBackup
from common.models.user import User
from core.lifespan import runtime
from services.minecraft_notify import notify_friends_online, notify_server_started, notify_server_stopping
from services.minecraft_stats_service import (
    DEFAULT_STOP_GRACE_SEC,
    HEARTBEAT_GAP_SEC,
    clear_stopping,
    close_open_sessions,
    ensure_utc,
    handle_player_join,
    handle_player_quit,
    is_push_mode,
    mark_push_mode,
    set_stopping,
    sync_sessions_from_heartbeat,
    utcnow,
)
from services.minecraft_access_service import (
    ban_player,
    check_mc_access,
    format_ban_message,
    generate_mc_uuid,
    get_live_server_state,
    is_ban_active,
    is_whitelist_active,
    set_mc_nickname,
    set_whitelist_status,
    unban_player,
)
from web.api.dependencies import get_current_admin, get_current_user, get_db_session

logger = logging.getLogger("web.api.minecraft")

# Cache helpers live in services.mc_cache so services can share them; the old
# underscore names stay importable from here for existing callers and tests.
from services.mc_cache import (  # noqa: E402
    _fallback_cache,
    cache_delete as _cache_delete,
    cache_get as _cache_get,
    cache_set as _cache_set,
    cache_set_nx as _cache_set_nx,
)


async def _delete_mc_otp_message_delayed(
    chat_id: int,
    message_id: int,
    pin_key: str,
    msg_key: str,
) -> None:
    """Deletes the Minecraft OTP message after 180 seconds if it has not been verified."""
    await asyncio.sleep(180)
    if await _cache_get(pin_key) is not None:
        if runtime.bot:
            try:
                await runtime.bot.delete_message(chat_id=chat_id, message_id=message_id)
            except Exception as exc:
                logger.debug(f"Delayed deletion of MC OTP message failed or already deleted: {exc}")
        await _cache_delete(pin_key, msg_key)


async def get_existing_whitelist_or_session_nick(
    session: AsyncSession,
    user_id: int,
) -> Optional[str]:
    """Retrieve existing persistent nickname from whitelist or most recent session for the user."""
    # 1. Whitelist table
    wl_stmt = select(MinecraftWhitelist).where(MinecraftWhitelist.user_id == user_id)
    wl = (await session.execute(wl_stmt)).scalar_one_or_none()
    if wl and wl.nickname and wl.nickname.strip():
        return wl.nickname.strip()

    # 2. Most recent MinecraftSession
    sess_stmt = (
        select(MinecraftSession.minecraft_nickname)
        .where(
            MinecraftSession.user_id == user_id,
            MinecraftSession.minecraft_nickname.isnot(None),
            MinecraftSession.minecraft_nickname != "",
        )
        .order_by(MinecraftSession.id.desc())
    )
    sess_res = await session.execute(sess_stmt)
    recent_nick = sess_res.scalars().first()
    if recent_nick and recent_nick.strip():
        return recent_nick.strip()

    return None


async def get_optional_mc_user(
    request: Request,
    session: AsyncSession = Depends(get_db_session),
) -> tuple[Optional[User], Optional[str]]:
    """Extract authenticated Minecraft user and player nickname from Bearer token."""
    auth_header = request.headers.get("Authorization")
    if not auth_header or not auth_header.startswith("Bearer "):
        return None, None

    token = auth_header.split(" ", 1)[1].strip()
    if not token:
        return None, None

    # Check cache / Redis
    sess_str = await _cache_get(f"mc:session:{token}")
    if sess_str:
        try:
            sess_data = json.loads(sess_str)
            user_id = sess_data.get("user_id")
            if user_id:
                stmt = select(User).where(User.telegram_id == user_id)
                user = (await session.execute(stmt)).scalar_one_or_none()
                if user:
                    return user, sess_data.get("minecraft_nickname")
        except Exception as exc:
            logger.warning(f"Error deserializing session cache for {token}: {exc}")

    # Check database
    try:
        stmt = select(MinecraftSession).where(
            MinecraftSession.session_token == token,
            MinecraftSession.is_active == True,
        )
        res = await session.execute(stmt)
        mc_sess = res.scalar_one_or_none()
        if mc_sess:
            user_stmt = select(User).where(User.telegram_id == mc_sess.user_id)
            user = (await session.execute(user_stmt)).scalar_one_or_none()
            if user:
                return user, mc_sess.minecraft_nickname
    except Exception as exc:
        logger.warning(f"Error querying session from DB: {exc}")

    return None, None


class SlashRouter(APIRouter):
    """APIRouter that handles requests with or without trailing slash without strict redirect issues."""
    def __init__(self, *args, **kwargs):
        kwargs.setdefault("redirect_slashes", False)
        super().__init__(*args, **kwargs)

    def api_route(self, path: str, **kwargs):
        def decorator(func):
            super(SlashRouter, self).api_route(path, **kwargs)(func)
            alt_path = path.rstrip("/") + "/" if not path.endswith("/") else path.rstrip("/")
            if alt_path != path:
                alt_kwargs = dict(kwargs)
                alt_kwargs["include_in_schema"] = False
                super(SlashRouter, self).api_route(alt_path, **alt_kwargs)(func)
            return func
        return decorator


# Subrouters with redirect_slashes=False to prevent 307 redirects for HTTP clients
mc_auth_router = SlashRouter(prefix="/auth", tags=["Minecraft Client Auth"])
mc_server_router = SlashRouter(prefix="/server", tags=["Minecraft Server Info"])
mc_friends_router = SlashRouter(prefix="/friends", tags=["Minecraft Friends"])



# --------------------------------------------------------------------------
# 1. Auth Endpoints (/api/auth)
# --------------------------------------------------------------------------
@mc_auth_router.post("/request-code", response_model=MinecraftRequestCodeResponse)
async def request_code(
    payload: MinecraftRequestCodePayload,
    session: AsyncSession = Depends(get_db_session),
):
    """
    Request 6-digit verification PIN for Minecraft authentication.
    Normalizes tag, finds user by telegram username, caches PIN in Redis for 3 minutes,
    dispatches code to user's Telegram chat, and schedules deletion after 3 minutes.
    """
    clean_tag = (payload.telegram_tag or payload.tag or "").strip().lstrip("@").lower()
    if not clean_tag:
        raise HTTPException(
            status_code=404,
            detail="User not registered in @aitu_gaming_bot. Please start the bot first.",
        )

    stmt = select(User).where(func.lower(User.username) == clean_tag)
    res = await session.execute(stmt)
    user = res.scalar_one_or_none()

    if not user:
        raise HTTPException(
            status_code=404,
            detail="User not registered in @aitu_gaming_bot. Please start the bot first.",
        )

    redis_key = f"auth:pin:{clean_tag}"
    msg_key = f"auth:pin:msg:{clean_tag}"

    # Delete previous pending OTP message if user requested a new code
    prev_msg_id = await _cache_get(msg_key)
    if prev_msg_id and runtime.bot:
        try:
            await runtime.bot.delete_message(chat_id=user.telegram_id, message_id=int(prev_msg_id))
        except Exception:
            pass

    # Generate secure 6-digit numeric PIN
    pin = f"{secrets.randbelow(900000) + 100000:06d}"

    # Dispatch to Telegram chat via Bot
    msg_id: Optional[int] = None
    if runtime.bot:
        try:
            msg = await runtime.bot.send_message(
                chat_id=user.telegram_id,
                text=f"🔑 Your AITU Minecraft verification code: <b>{pin}</b>. Valid for 3 minutes.",
                parse_mode="HTML",
            )
            if msg and hasattr(msg, "message_id"):
                msg_id = msg.message_id
        except Exception as exc:
            logger.warning(f"Could not send Telegram PIN message to {user.telegram_id}: {exc}")

    # Store in Redis / fallback cache with 3-minute TTL (180s)
    nick = (payload.minecraft_nickname or payload.mc_nick or "Player").strip()
    pin_data = {
        "pin": pin,
        "mc_nick": nick,
        "user_id": user.telegram_id,
        "message_id": msg_id,
    }
    await _cache_set(redis_key, json.dumps(pin_data), ex=180)
    if msg_id:
        await _cache_set(msg_key, str(msg_id), ex=180)
        asyncio.create_task(
            _delete_mc_otp_message_delayed(
                chat_id=user.telegram_id,
                message_id=msg_id,
                pin_key=redis_key,
                msg_key=msg_key,
            )
        )

    return MinecraftRequestCodeResponse(
        status="code_sent",
        message="Verification code sent to Telegram",
    )


@mc_auth_router.post("/verify", response_model=MinecraftVerifyResponse)
async def verify_code(
    payload: MinecraftVerifyPayload,
    session: AsyncSession = Depends(get_db_session),
):
    """
    Verify 6-digit PIN, generate persistent session token, save session in DB & Redis,
    link Minecraft nickname, immediately delete the OTP message from Telegram, and invalidate the PIN.
    Strictly READ-ONLY for users.minecraft_nickname and minecraft_whitelist: the launcher nickname
    must NEVER alter or mutate the persistent database nickname. Nickname is changed solely via Telegram bot.
    """
    clean_tag = (payload.telegram_tag or payload.tag or "").strip().lstrip("@").lower()
    code_val = str(payload.code if payload.code is not None else (payload.pin or "")).strip()

    if not clean_tag or not code_val:
        raise HTTPException(status_code=400, detail="Invalid request parameters: tag and code/pin required")

    redis_key = f"auth:pin:{clean_tag}"
    msg_key = f"auth:pin:msg:{clean_tag}"

    cached_str = await _cache_get(redis_key)
    if not cached_str:
        raise HTTPException(status_code=400, detail="Invalid or expired code")

    try:
        cached_data = json.loads(cached_str)
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid or expired code")

    if str(cached_data.get("pin")).strip() != code_val:
        raise HTTPException(status_code=400, detail="Invalid or expired code")

    # 1. Fetch user by telegram_id / tag
    user_id = cached_data.get("user_id")
    user = None
    if user_id:
        user_stmt = select(User).where(User.telegram_id == user_id)
        user = (await session.execute(user_stmt)).scalar_one_or_none()

    if not user:
        if clean_tag.isdigit():
            stmt = select(User).where(
                or_(User.telegram_id == int(clean_tag), func.lower(User.username) == clean_tag)
            )
        else:
            stmt = select(User).where(func.lower(User.username) == clean_tag)
        user = (await session.execute(stmt)).scalar_one_or_none()

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    if await is_ban_active(user, session):
        raise HTTPException(status_code=403, detail=format_ban_message(user))

    # Delete OTP message from Telegram upon submission
    message_id = cached_data.get("message_id")
    if not message_id:
        cached_msg_id = await _cache_get(msg_key)
        if cached_msg_id:
            try:
                message_id = int(cached_msg_id)
            except (ValueError, TypeError):
                pass

    if runtime.bot and message_id:
        try:
            await runtime.bot.delete_message(chat_id=user.telegram_id, message_id=int(message_id))
        except Exception as exc:
            logger.debug(f"Could not delete Telegram OTP message on verify: {exc}")

    # Delete used PIN and message tracking from Redis/cache immediately
    await _cache_delete(redis_key, msg_key)

    # 2. Check if a persistent nickname already exists in DB (strictly read-only lookup)
    existing_nick = (
        user.minecraft_nickname.strip()
        if user.minecraft_nickname and user.minecraft_nickname.strip()
        else None
    ) or (await get_existing_whitelist_or_session_nick(session, user.telegram_id))

    # 3. Resolve effective nickname: DB nickname ALWAYS takes precedence.
    # The client launcher cannot mutate or set the persistent DB nickname.
    client_nick = (payload.minecraft_nickname or payload.mc_nick or cached_data.get("mc_nick") or "").strip()
    effective_nick = existing_nick if existing_nick else (client_nick or "Player")

    # NOTE: user.minecraft_nickname and minecraft_whitelist are strictly READ-ONLY here.
    # Nickname changes in the database are EXCLUSIVELY done via the Telegram bot.

    # Generate persistent cryptographically secure session token
    session_token = uuid.uuid4().hex

    # 4. Create active minecraft_sessions entry for this session token
    mc_session = MinecraftSession(
        user_id=user.telegram_id,
        session_token=session_token,
        minecraft_nickname=effective_nick,
        is_active=True,
    )
    session.add(mc_session)

    await session.commit()

    # Save session in Redis
    session_payload = {
        "session_token": session_token,
        "user_id": user.telegram_id,
        "username": user.username or clean_tag,
        "minecraft_nickname": effective_nick,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
    await _cache_set(f"mc:session:{session_token}", json.dumps(session_payload), ex=86400 * 30)
    await _cache_set(f"mc:user_session:{user.telegram_id}", session_token, ex=86400 * 30)

    wl_check = (
        await session.execute(select(MinecraftWhitelist).where(MinecraftWhitelist.user_id == user.telegram_id))
    ).scalar_one_or_none()
    is_whitelisted = is_whitelist_active(user, wl_check)
    mc_uuid = generate_mc_uuid(user.telegram_id)

    formatted_tag = f"@{user.username}" if user.username else f"@{clean_tag}"
    return MinecraftVerifyResponse(
        status="success",
        session_token=session_token,
        token=session_token,
        telegram_id=user.telegram_id,
        username=user.username or clean_tag,
        telegram_tag=formatted_tag,
        tag=formatted_tag,
        minecraft_nickname=effective_nick,
        nickname=effective_nick,
        uuid=mc_uuid,
        allowed=is_whitelisted,
        reason=None if is_whitelisted else "Аккаунт не добавлен в вайтлист сервера",
    )


# --------------------------------------------------------------------------
# 2. Server Info, Self-Registration & Heartbeat (/api/server)
# --------------------------------------------------------------------------
def _verify_mc_server_secret(request: Request) -> None:
    """Validate Authorization: Bearer <MC_SERVER_API_SECRET> using constant-time compare."""
    expected = (settings.MC_SERVER_API_SECRET or "").strip()
    if not expected:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="MC_SERVER_API_SECRET is not configured",
        )
    auth_header = request.headers.get("Authorization") or ""
    if not auth_header.startswith("Bearer "):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Missing Bearer token")
    token = auth_header.split(" ", 1)[1].strip()
    if not token or not hmac.compare_digest(token, expected):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid server secret")


def _resolve_server_host(payload_host: Optional[str], request: Request) -> str:
    if payload_host and payload_host.strip():
        return payload_host.strip()
    xff = request.headers.get("X-Forwarded-For")
    if xff:
        first_ip = xff.split(",")[0].strip()
        if first_ip:
            return first_ip
    x_real_ip = request.headers.get("X-Real-IP")
    if x_real_ip and x_real_ip.strip():
        return x_real_ip.strip()
    if request.client and request.client.host:
        return request.client.host
    return "127.0.0.1"


async def _build_servers_snapshot(session: AsyncSession) -> list[dict]:
    stmt = select(MinecraftServer).order_by(MinecraftServer.id.asc())
    servers = (await session.execute(stmt)).scalars().all()
    snapshot: list[dict] = []
    for srv in servers:
        live_raw = await _cache_get(f"mc:server:{srv.server_id}:live")
        live_data = None
        if live_raw:
            try:
                live_data = json.loads(live_raw)
            except Exception:
                live_data = None
        is_online = live_data is not None
        snapshot.append({
            "server_id": srv.server_id,
            "name": srv.name,
            "public_address": srv.public_address,
            "game_host": srv.game_host,
            "game_port": srv.game_port,
            "http_port": srv.http_port,
            "api_url": f"http://{srv.game_host}:{srv.http_port}",
            "version": srv.version or settings.MINECRAFT_SERVER_VERSION,
            "status": "online" if is_online else "offline",
            "online": is_online,
            "players_online": live_data.get("online_count", 0) if live_data else 0,
            "max_players": live_data.get("max_players", srv.max_players) if live_data else srv.max_players,
            "tps": live_data.get("tps") if live_data else None,
            "mspt": live_data.get("mspt") if live_data else None,
            "players": live_data.get("players", []) if live_data else [],
            "last_seen_at": srv.last_seen_at.isoformat() if srv.last_seen_at else None,
        })
    return snapshot


@mc_server_router.post("/register")
async def register_minecraft_server(
    payload: MinecraftServerRegisterPayload,
    request: Request,
    session: AsyncSession = Depends(get_db_session),
):
    """Self-registration endpoint called by NeoForge server mod on startup."""
    _verify_mc_server_secret(request)
    game_host = _resolve_server_host(payload.public_host, request)
    now = datetime.now(timezone.utc)

    stmt = select(MinecraftServer).where(MinecraftServer.server_id == payload.server_id)
    srv = (await session.execute(stmt)).scalar_one_or_none()
    # Registration happens on server start: anyone still "online" there is left over from the last run.
    previous_seen = ensure_utc(srv.last_seen_at) if srv else None
    await close_open_sessions(session, payload.server_id, min(previous_seen or now, now), "server_started")
    if srv:
        srv.name = payload.server_name
        srv.public_address = payload.public_address
        srv.game_host = game_host
        srv.game_port = payload.game_port
        srv.http_port = payload.http_port
        srv.max_players = payload.max_players
        srv.version = payload.version
        srv.last_seen_at = now
    else:
        srv = MinecraftServer(
            server_id=payload.server_id,
            name=payload.server_name,
            public_address=payload.public_address,
            game_host=game_host,
            game_port=payload.game_port,
            http_port=payload.http_port,
            max_players=payload.max_players,
            version=payload.version,
            last_seen_at=now,
        )
        session.add(srv)

    await session.commit()
    await _cache_set(
        f"mc:server:{payload.server_id}:live",
        json.dumps({
            "server_id": payload.server_id,
            "tps": 20.0,
            "mspt": 0.0,
            "online_count": 0,
            "max_players": payload.max_players,
            "players": [],
            "updated_at": now.isoformat(),
        }),
        ex=45,
    )
    return {
        "status": "registered",
        "server_id": payload.server_id,
        "game_host": game_host,
        "game_port": payload.game_port,
    }


@mc_server_router.post("/heartbeat")
async def heartbeat_minecraft_server(
    payload: MinecraftServerHeartbeatPayload,
    request: Request,
    session: AsyncSession = Depends(get_db_session),
):
    """Updates live telemetry in Redis (TTL=45s) for a registered Minecraft server.

    Also keeps play sessions in sync while the server is in heartbeat mode (it has not
    pushed player_join/player_quit events yet), see services/minecraft_stats_service.py.
    """
    _verify_mc_server_secret(request)
    now = utcnow()

    stmt = select(MinecraftServer).where(MinecraftServer.server_id == payload.server_id)
    srv = (await session.execute(stmt)).scalar_one_or_none()
    previous_seen = ensure_utc(srv.last_seen_at) if srv else None
    if previous_seen and (now - previous_seen).total_seconds() > HEARTBEAT_GAP_SEC:
        # The server was silent (crash, network): whoever was online left at the last heartbeat.
        await close_open_sessions(session, payload.server_id, previous_seen, "heartbeat_gap")
    if srv:
        srv.last_seen_at = now
        srv.max_players = payload.max_players

    if not payload.online:
        await close_open_sessions(session, payload.server_id, now, "offline")
        await session.commit()
        await _cache_delete(f"mc:server:{payload.server_id}:live")
        return {"status": "offline", "server_id": payload.server_id}

    opened = []
    if not await is_push_mode(payload.server_id):
        opened, _ = await sync_sessions_from_heartbeat(
            session,
            payload.server_id,
            [p.model_dump() for p in payload.players],
            now,
        )
    await session.commit()
    if opened:
        await notify_friends_online(session, payload.server_id, opened)

    await _cache_set(
        f"mc:server:{payload.server_id}:live",
        json.dumps({
            "server_id": payload.server_id,
            "online": True,
            "uptime_sec": payload.uptime_sec,
            "tps": payload.tps,
            "mspt": payload.mspt,
            "online_count": payload.online_count,
            "max_players": payload.max_players,
            "players": [p.model_dump() for p in payload.players],
            "updated_at": now.isoformat(),
        }),
        ex=45,
    )
    return {"status": "ok", "server_id": payload.server_id}


@mc_server_router.post("/unregister")
async def unregister_minecraft_server(
    payload: MinecraftServerUnregisterPayload,
    request: Request,
    session: AsyncSession = Depends(get_db_session),
):
    """Marks a Minecraft server offline immediately by removing its live Redis key."""
    _verify_mc_server_secret(request)
    if await close_open_sessions(session, payload.server_id, utcnow(), "offline"):
        await session.commit()
    await _cache_delete(f"mc:server:{payload.server_id}:live")
    return {"status": "unregistered", "server_id": payload.server_id}


EVENT_CLOCK_SKEW_SEC = 60
EVENT_MAX_AGE_SEC = 3600


def _event_time(timestamp: Optional[datetime], now: datetime) -> datetime:
    """Trust the server clock only within sane bounds (queued events, small skew)."""
    if timestamp is None:
        return now
    ts = ensure_utc(timestamp)
    if (ts - now).total_seconds() > EVENT_CLOCK_SKEW_SEC or (now - ts).total_seconds() > EVENT_MAX_AGE_SEC:
        return now
    return min(ts, now)


@mc_server_router.post("/events")
async def server_push_event(
    payload: MinecraftServerEventPayload,
    request: Request,
    session: AsyncSession = Depends(get_db_session),
):
    """Push events from the server plugin/mod. Contract: README.md, "Minecraft server events".

    The first player_join/player_quit from a server switches it from heartbeat-diff
    session tracking to precise event tracking.
    """
    _verify_mc_server_secret(request)
    from services.audit_service import log_audit_event

    now = utcnow()
    at = _event_time(payload.timestamp, now)
    server_id = payload.server_id
    result: dict = {"status": "ok", "event": payload.event, "server_id": server_id}

    if payload.event in ("player_join", "player_quit"):
        await mark_push_mode(server_id)
        player = payload.player
        if payload.event == "player_join":
            play = await handle_player_join(session, server_id, player.uuid, player.name, at, player.telegram_id)
            await session.commit()
            await notify_friends_online(session, server_id, [play])
        else:
            result["closed_sessions"] = await handle_player_quit(session, server_id, player.uuid, at)
            await session.commit()
        return result

    if payload.event == "server_stopping":
        reason = payload.reason or "restart"
        grace = payload.grace_period_sec if payload.grace_period_sec is not None else DEFAULT_STOP_GRACE_SEC
        result["closed_sessions"] = await close_open_sessions(session, server_id, at, "server_stopping")
        await log_audit_event(
            session=session,
            category="server",
            summary=f"🛑 Сервер {server_id}: {'перезапуск' if reason == 'restart' else 'остановка'} (ожидание {grace} с)",
        )
        await session.commit()
        await set_stopping(server_id, reason, grace)
        await _cache_delete(f"mc:notify:started:{server_id}")
        await notify_server_stopping(session, server_id, reason, grace)
        return result

    if payload.event == "server_started":
        await clear_stopping(server_id)
        srv = (
            await session.execute(select(MinecraftServer).where(MinecraftServer.server_id == server_id))
        ).scalar_one_or_none()
        last_seen = ensure_utc(srv.last_seen_at) if srv else None
        ended_at = min(last_seen, at) if last_seen else at
        result["closed_sessions"] = await close_open_sessions(session, server_id, ended_at, "server_started")
        await log_audit_event(session=session, category="server", summary=f"✅ Сервер {server_id} запущен")
        await session.commit()
        await _cache_delete(f"mc:notify:stopping:{server_id}")
        await notify_server_started(session, server_id)
        return result

    # backup_completed
    backup_status = payload.status or "success"
    session.add(
        MinecraftBackup(
            server_id=server_id,
            created_at=at,
            status=backup_status,
            size_mb=payload.size_mb,
            message=payload.message,
        )
    )
    size_label = f", {payload.size_mb:.1f} МБ" if payload.size_mb is not None else ""
    await log_audit_event(
        session=session,
        category="server",
        summary=f"💾 Бэкап {server_id}: {'успешно' if backup_status == 'success' else 'ОШИБКА'}{size_label}",
    )
    await session.commit()
    if backup_status == "failed":
        from services.minecraft_alerts import alert_backup_failed
        from services.minecraft_notify import get_server_display

        server_name, _ = await get_server_display(session, server_id)
        await alert_backup_failed(server_id, server_name, payload.message)
    return result


@mc_server_router.get("/info", response_model=MinecraftServerInfoResponse)
async def get_server_info(session: AsyncSession = Depends(get_db_session)):
    """Returns live server status and connection information."""
    servers = await _build_servers_snapshot(session)
    if servers:
        primary = next((s for s in servers if s["online"]), servers[0])
        total_online = sum(s["players_online"] for s in servers if s["online"])
        total_max = sum(s["max_players"] for s in servers)
        return MinecraftServerInfoResponse(
            ip=primary["public_address"],
            name=primary["name"],
            online=total_online,
            max_players=total_max,
            motd=settings.MINECRAFT_SERVER_MOTD,
            tps=primary["tps"],
            servers=servers,
        )
    return MinecraftServerInfoResponse(
        ip=settings.MINECRAFT_SERVER_IP,
        name=settings.MINECRAFT_SERVER_NAME,
        online=settings.MINECRAFT_DEFAULT_ONLINE,
        max_players=settings.MINECRAFT_MAX_PLAYERS,
        motd=settings.MINECRAFT_SERVER_MOTD,
        servers=[],
    )


@mc_server_router.api_route("/verify-token", methods=["GET", "POST"], response_model=MinecraftTokenVerifyResponse)
@mc_auth_router.api_route("/validate-token", methods=["GET", "POST"], response_model=MinecraftTokenVerifyResponse)
@mc_auth_router.api_route("/verify-token", methods=["GET", "POST"], response_model=MinecraftTokenVerifyResponse)
@mc_auth_router.api_route("/session/verify", methods=["GET", "POST"], response_model=MinecraftTokenVerifyResponse)
async def verify_server_token(
    request: Request,
    payload: Optional[MinecraftTokenVerifyPayload] = None,
    session: AsyncSession = Depends(get_db_session),
):
    """
    Validate a client's session token for the Minecraft server mod.
    Accepts token via JSON body, query params (?token=...), or Authorization: Bearer header.
    Verifies active session, checks whitelist status, and returns telegram ID & verified nickname.
    Strictly READ-ONLY: never mutates user or whitelist nickname in the database.
    """
    token = None
    if payload:
        if payload.token:
            token = payload.token.strip()
        elif payload.session_token:
            token = payload.session_token.strip()

    if not token:
        # Check query parameters
        param_token = request.query_params.get("token") or request.query_params.get("session_token")
        if param_token:
            token = param_token.strip()

    if not token:
        auth_header = request.headers.get("Authorization")
        if auth_header and auth_header.startswith("Bearer "):
            token = auth_header.split(" ", 1)[1].strip()

    if not token:
        try:
            body_json = await request.json()
            if isinstance(body_json, dict):
                raw_token = body_json.get("token") or body_json.get("session_token")
                if raw_token:
                    token = str(raw_token).strip()
        except Exception:
            pass

    if not token:
        return MinecraftTokenVerifyResponse(
            valid=False,
            status="error",
            error="Session token is required",
        )

    # 1. Check Redis / fallback cache
    sess_str = await _cache_get(f"mc:session:{token}")
    user_id = None
    cached_nick = None
    if sess_str:
        try:
            sess_data = json.loads(sess_str)
            user_id = sess_data.get("user_id")
            cached_nick = sess_data.get("minecraft_nickname")
        except Exception:
            pass

    # 2. Query session from database
    stmt = select(MinecraftSession).where(
        MinecraftSession.session_token == token,
        MinecraftSession.is_active == True,
    )
    res = await session.execute(stmt)
    mc_sess = res.scalar_one_or_none()
    if mc_sess:
        user_id = mc_sess.user_id
        if not cached_nick:
            cached_nick = mc_sess.minecraft_nickname

    if not user_id:
        return MinecraftTokenVerifyResponse(
            valid=False,
            status="error",
            error="Invalid or expired session token",
        )

    # 3. Retrieve User
    user_stmt = select(User).where(User.telegram_id == user_id)
    user = (await session.execute(user_stmt)).scalar_one_or_none()
    if not user:
        return MinecraftTokenVerifyResponse(
            valid=False,
            status="error",
            error="Associated user not found",
        )

    # 4. Check Whitelist & Ban status
    wl_stmt = select(MinecraftWhitelist).where(MinecraftWhitelist.user_id == user_id)
    wl = (await session.execute(wl_stmt)).scalar_one_or_none()
    is_whitelisted = is_whitelist_active(user, wl)
    allowed, deny_reason = await check_mc_access(user, wl, session)
    mc_uuid = generate_mc_uuid(user.telegram_id)

    # Resolve persistent nickname from DB (user.minecraft_nickname, wl.nickname, mc_sess.minecraft_nickname)
    persistent_nick = None
    if user.minecraft_nickname and user.minecraft_nickname.strip():
        persistent_nick = user.minecraft_nickname.strip()
    elif wl and wl.nickname and wl.nickname.strip():
        persistent_nick = wl.nickname.strip()
    elif mc_sess and mc_sess.minecraft_nickname and mc_sess.minecraft_nickname.strip():
        persistent_nick = mc_sess.minecraft_nickname.strip()
    elif cached_nick and cached_nick.strip():
        persistent_nick = cached_nick.strip()

    fallback_client_nick = (
        (payload.launcher_nickname or payload.player_name or payload.username or "").strip()
        if payload
        else ""
    )
    verified_nick = persistent_nick or fallback_client_nick or (user.username if user.username else "Player")

    formatted_tag = f"@{user.username}" if user.username else f"@{verified_nick}"
    role_str = user.role.value if hasattr(user.role, "value") else str(user.role)

    return MinecraftTokenVerifyResponse(
        valid=True,
        allowed=allowed,
        status="success" if allowed else "denied",
        telegram_id=user.telegram_id,
        telegram_tag=formatted_tag,
        minecraft_nickname=verified_nick,
        nickname=verified_nick,
        player_name=verified_nick,
        uuid=mc_uuid,
        is_whitelisted=is_whitelisted,
        role=role_str.lower() if role_str else "player",
        reason=deny_reason,
        error=deny_reason,
    )


# --------------------------------------------------------------------------
# 3. Friends Endpoints (/api/friends)
# --------------------------------------------------------------------------
@mc_friends_router.get("/list", response_model=MinecraftFriendsListResponse)
async def get_friends_list(
    auth_data: tuple[Optional[User], Optional[str]] = Depends(get_optional_mc_user),
    session: AsyncSession = Depends(get_db_session),
):
    """
    Get friends list for authenticated player.
    Returns foundation mock data if unauthenticated or when no friendships exist.
    """
    user, _ = auth_data

    foundation_mock = [
        MinecraftFriendItem(
            nickname="Student123",
            telegram_tag="@student",
            status="online",
            activity="Playing on AITU SMP",
        )
    ]

    if not user:
        return MinecraftFriendsListResponse(friends=foundation_mock)

    # Query friendships
    stmt = select(MinecraftFriendship).where(MinecraftFriendship.user_id == user.telegram_id)
    res = await session.execute(stmt)
    friendships = res.scalars().all()

    if not friendships:
        return MinecraftFriendsListResponse(friends=foundation_mock)

    friend_items: list[MinecraftFriendItem] = []
    for f in friendships:
        f_user_stmt = select(User).where(User.telegram_id == f.friend_id)
        f_user = (await session.execute(f_user_stmt)).scalar_one_or_none()

        wl_stmt = select(MinecraftWhitelist).where(MinecraftWhitelist.user_id == f.friend_id)
        wl = (await session.execute(wl_stmt)).scalar_one_or_none()

        nick = wl.nickname if wl else (f_user.username if f_user and f_user.username else f"User_{f.friend_id}")
        tag = f"@{f_user.username}" if f_user and f_user.username else f"@{nick}"

        friend_items.append(
            MinecraftFriendItem(
                nickname=nick,
                telegram_tag=tag,
                status="online",
                activity="Playing on AITU SMP",
            )
        )

    return MinecraftFriendsListResponse(friends=friend_items)


@mc_friends_router.get("/requests", response_model=MinecraftFriendRequestsResponse)
async def get_friend_requests(
    auth_data: tuple[Optional[User], Optional[str]] = Depends(get_optional_mc_user),
    session: AsyncSession = Depends(get_db_session),
):
    """
    Get pending incoming friend requests.
    Returns empty list if unauthenticated or no requests pending.
    """
    user, _ = auth_data
    if not user:
        return MinecraftFriendRequestsResponse(requests=[])

    stmt = select(MinecraftFriendRequest).where(
        MinecraftFriendRequest.receiver_id == user.telegram_id,
        MinecraftFriendRequest.status == "pending",
    )
    res = await session.execute(stmt)
    requests = res.scalars().all()

    items: list[MinecraftFriendRequestItem] = []
    for req in requests:
        s_user_stmt = select(User).where(User.telegram_id == req.sender_id)
        s_user = (await session.execute(s_user_stmt)).scalar_one_or_none()

        wl_stmt = select(MinecraftWhitelist).where(MinecraftWhitelist.user_id == req.sender_id)
        wl = (await session.execute(wl_stmt)).scalar_one_or_none()

        nick = wl.nickname if wl else (s_user.username if s_user and s_user.username else f"User_{req.sender_id}")
        tag = f"@{s_user.username}" if s_user and s_user.username else f"@{nick}"

        items.append(
            MinecraftFriendRequestItem(
                request_id=req.id,
                id=req.id,
                from_nickname=nick,
                from_tag=tag,
                status=req.status,
            )
        )

    return MinecraftFriendRequestsResponse(requests=items)


@mc_friends_router.post("/request", response_model=MinecraftStatusResponse)
async def send_friend_request(
    payload: MinecraftFriendSendRequestPayload,
    auth_data: tuple[Optional[User], Optional[str]] = Depends(get_optional_mc_user),
    session: AsyncSession = Depends(get_db_session),
):
    """
    Send friend request by @tag, email, or nickname.
    Returns {"status": "request_sent"}.
    """
    user, _ = auth_data
    clean_query = payload.query.strip().lstrip("@").lower()

    if user and clean_query:
        target_stmt = select(User).where(
            or_(
                func.lower(User.username) == clean_query,
                func.lower(User.email) == clean_query,
                func.lower(User.barcode) == clean_query,
            )
        )
        target_user = (await session.execute(target_stmt)).scalar_one_or_none()

        if not target_user:
            wl_stmt = select(MinecraftWhitelist).where(func.lower(MinecraftWhitelist.nickname) == clean_query)
            wl_target = (await session.execute(wl_stmt)).scalar_one_or_none()
            if wl_target:
                target_user = (
                    await session.execute(select(User).where(User.telegram_id == wl_target.user_id))
                ).scalar_one_or_none()

        if target_user and target_user.telegram_id != user.telegram_id:
            # Check existing pending request
            existing_stmt = select(MinecraftFriendRequest).where(
                MinecraftFriendRequest.sender_id == user.telegram_id,
                MinecraftFriendRequest.receiver_id == target_user.telegram_id,
                MinecraftFriendRequest.status == "pending",
            )
            existing = (await session.execute(existing_stmt)).scalar_one_or_none()
            if not existing:
                new_req = MinecraftFriendRequest(
                    sender_id=user.telegram_id,
                    receiver_id=target_user.telegram_id,
                    status="pending",
                )
                session.add(new_req)
                await session.commit()

    return MinecraftStatusResponse(status="request_sent")


@mc_friends_router.post("/accept", response_model=MinecraftStatusResponse)
async def accept_friend_request(
    payload: MinecraftFriendActionPayload,
    auth_data: tuple[Optional[User], Optional[str]] = Depends(get_optional_mc_user),
    session: AsyncSession = Depends(get_db_session),
):
    """
    Accept pending friend request by request_id or target_tag.
    Returns {"status": "accepted"}.
    """
    user, _ = auth_data
    if user:
        req = None
        if payload.request_id is not None:
            stmt = select(MinecraftFriendRequest).where(
                MinecraftFriendRequest.id == payload.request_id,
                MinecraftFriendRequest.receiver_id == user.telegram_id,
                MinecraftFriendRequest.status == "pending",
            )
            req = (await session.execute(stmt)).scalar_one_or_none()

        elif payload.target_tag:
            clean_tag = payload.target_tag.strip().lstrip("@").lower()
            sender_stmt = select(User).where(func.lower(User.username) == clean_tag)
            sender_user = (await session.execute(sender_stmt)).scalar_one_or_none()
            if sender_user:
                stmt = select(MinecraftFriendRequest).where(
                    MinecraftFriendRequest.sender_id == sender_user.telegram_id,
                    MinecraftFriendRequest.receiver_id == user.telegram_id,
                    MinecraftFriendRequest.status == "pending",
                )
                req = (await session.execute(stmt)).scalar_one_or_none()

        if req:
            req.status = "accepted"
            # Bidirectional friendship
            f1_stmt = select(MinecraftFriendship).where(
                MinecraftFriendship.user_id == user.telegram_id,
                MinecraftFriendship.friend_id == req.sender_id,
            )
            f1 = (await session.execute(f1_stmt)).scalar_one_or_none()
            if not f1:
                session.add(MinecraftFriendship(user_id=user.telegram_id, friend_id=req.sender_id))

            f2_stmt = select(MinecraftFriendship).where(
                MinecraftFriendship.user_id == req.sender_id,
                MinecraftFriendship.friend_id == user.telegram_id,
            )
            f2 = (await session.execute(f2_stmt)).scalar_one_or_none()
            if not f2:
                session.add(MinecraftFriendship(user_id=req.sender_id, friend_id=user.telegram_id))

            await session.commit()

    return MinecraftStatusResponse(status="accepted")


@mc_friends_router.post("/decline", response_model=MinecraftStatusResponse)
async def decline_friend_request(
    payload: MinecraftFriendActionPayload,
    auth_data: tuple[Optional[User], Optional[str]] = Depends(get_optional_mc_user),
    session: AsyncSession = Depends(get_db_session),
):
    """
    Decline pending friend request by request_id or target_tag.
    Returns {"status": "declined"}.
    """
    user, _ = auth_data
    if user:
        req = None
        if payload.request_id is not None:
            stmt = select(MinecraftFriendRequest).where(
                MinecraftFriendRequest.id == payload.request_id,
                MinecraftFriendRequest.receiver_id == user.telegram_id,
                MinecraftFriendRequest.status == "pending",
            )
            req = (await session.execute(stmt)).scalar_one_or_none()

        elif payload.target_tag:
            clean_tag = payload.target_tag.strip().lstrip("@").lower()
            sender_stmt = select(User).where(func.lower(User.username) == clean_tag)
            sender_user = (await session.execute(sender_stmt)).scalar_one_or_none()
            if sender_user:
                stmt = select(MinecraftFriendRequest).where(
                    MinecraftFriendRequest.sender_id == sender_user.telegram_id,
                    MinecraftFriendRequest.receiver_id == user.telegram_id,
                    MinecraftFriendRequest.status == "pending",
                )
                req = (await session.execute(stmt)).scalar_one_or_none()

        if req:
            req.status = "declined"
            await session.commit()

    return MinecraftStatusResponse(status="declined")


# Parent router: prefix="/api" with redirect_slashes=False
minecraft_router = SlashRouter(prefix="/api", redirect_slashes=False)
minecraft_router.include_router(mc_auth_router)
minecraft_router.include_router(mc_server_router)
minecraft_router.include_router(mc_friends_router)


# =========================================================================
# Admin Minecraft Management Router (/api/admin/minecraft)
# =========================================================================

from pydantic import BaseModel, Field

minecraft_admin_router = APIRouter(prefix="/minecraft", tags=["Admin Minecraft"])


class MinecraftAdminWhitelistAddRequest(BaseModel):
    nickname: str = Field(..., min_length=3, max_length=32)
    barcode: Optional[str] = Field(None, description="Optional 6-digit student barcode to link")
    server_id: Optional[str] = Field(None, description="Target server slug/id for isolated whitelist")
    platform: str = Field("java", description="Platform: java or bedrock")


@minecraft_admin_router.get("/status")
async def get_minecraft_admin_status(
    session: AsyncSession = Depends(get_db_session),
    admin: User = Depends(get_current_admin),
):
    """Returns live status for all Minecraft servers and isolated whitelist counts."""
    legacy_wl_count = (await session.execute(select(func.count(MinecraftWhitelist.id)))).scalar_one() or 0
    legacy_active_wl_count = (
        await session.execute(
            select(func.count(MinecraftWhitelist.id)).where(MinecraftWhitelist.is_active == True)
        )
    ).scalar_one() or 0
    active_sessions_count = (
        await session.execute(
            select(func.count(MinecraftSession.id)).where(MinecraftSession.is_active == True)
        )
    ).scalar_one() or 0

    access_counts_rows = (
        await session.execute(
            select(MinecraftServerAccess.server_slug, func.count(MinecraftServerAccess.id))
            .where(MinecraftServerAccess.status == "approved")
            .group_by(MinecraftServerAccess.server_slug)
        )
    ).all()
    access_counts = {slug: cnt for slug, cnt in access_counts_rows}

    servers = await _build_servers_snapshot(session)
    known_ids = {s["server_id"] for s in servers}

    for slug, info in settings.NORTHGRID_SERVERS.items():
        if slug not in known_ids:
            is_modded = slug == "northgrid-modded"
            servers.append({
                "server_id": slug,
                "name": info.get("name", slug),
                "public_address": info.get("address", "mc.y-not-devs.com"),
                "game_host": info.get("address", "mc.y-not-devs.com"),
                "game_port": int(info.get("java_port", 25565)) if str(info.get("java_port", "")).isdigit() else 25565,
                "http_port": 25565,
                "api_url": "",
                "version": "1.21.1 NeoForge" if is_modded else "Paper 26.3",
                "status": "offline",
                "online": False,
                "players_online": 0,
                "max_players": 50,
                "tps": None,
                "mspt": None,
                "players": [],
                "last_seen_at": None,
            })

    for s in servers:
        sid = s["server_id"]
        if sid == "northgrid-modded":
            s["whitelist_count"] = legacy_active_wl_count + access_counts.get(sid, 0)
        else:
            s["whitelist_count"] = access_counts.get(sid, 0)

    if servers:
        primary = next((s for s in servers if s["online"]), servers[0])
        any_online = any(s["online"] for s in servers)
        players_online = sum(s["players_online"] for s in servers if s["online"])
        max_players = sum(s["max_players"] for s in servers)
        server_host = primary["public_address"]
        server_version = primary["version"]
        tps = primary["tps"]
        mspt = primary["mspt"]
    else:
        any_online = False
        players_online = 0
        max_players = settings.MINECRAFT_MAX_PLAYERS
        server_host = getattr(settings, "MINECRAFT_SERVER_IP", "mc.y-not-devs.com")
        server_version = getattr(settings, "MINECRAFT_SERVER_VERSION", "Create 1.21.1 NeoForge")
        tps = None
        mspt = None

    return {
        "online": any_online,
        "server_host": server_host,
        "players_online": players_online,
        "max_players": max_players,
        "tps": tps,
        "mspt": mspt,
        "whitelist_count": legacy_wl_count,
        "active_whitelist_count": legacy_active_wl_count,
        "active_sessions_count": active_sessions_count,
        "server_version": server_version,
        "servers": servers,
    }


@minecraft_admin_router.get("/whitelist")
async def list_minecraft_whitelist(
    server_id: Optional[str] = Query(None),
    query: Optional[str] = Query(None),
    limit: int = Query(50, ge=1, le=100),
    offset: int = Query(0, ge=0),
    session: AsyncSession = Depends(get_db_session),
    admin: User = Depends(get_current_admin),
):
    """Lists whitelisted players isolated by server_id (or legacy MinecraftWhitelist when omitted/modded)."""
    use_per_server = bool(server_id and server_id != "northgrid-modded")
    if use_per_server:
        stmt = (
            select(MinecraftServerAccess, User)
            .outerjoin(User, User.telegram_id == MinecraftServerAccess.user_id)
            .where(
                MinecraftServerAccess.server_slug == server_id,
                MinecraftServerAccess.status == "approved",
            )
        )
        if query:
            pattern = f"%{query}%"
            stmt = stmt.where(
                or_(
                    MinecraftServerAccess.mc_nickname.ilike(pattern),
                    User.first_name.ilike(pattern),
                    User.last_name.ilike(pattern),
                    User.barcode.ilike(pattern),
                    User.academic_group.ilike(pattern),
                    User.username.ilike(pattern),
                )
            )
        count_stmt = select(func.count()).select_from(stmt.subquery())
        total = (await session.execute(count_stmt)).scalar_one()
        stmt = stmt.order_by(MinecraftServerAccess.created_at.desc()).limit(limit).offset(offset)
        results = (await session.execute(stmt)).all()
        items = []
        for acc, user in results:
            items.append({
                "id": acc.id,
                "server_id": acc.server_slug,
                "nickname": acc.mc_nickname,
                "platform": acc.platform,
                "is_active": acc.status == "approved",
                "user_id": acc.user_id,
                "created_at": acc.created_at,
                "student_name": f"{user.first_name or ''} {user.last_name or ''}".strip() if user else None,
                "barcode": user.barcode if user else None,
                "academic_group": user.academic_group if user else None,
                "username": user.username if user else None,
            })
        return {
            "items": items,
            "total": total,
            "limit": limit,
            "offset": offset,
            "server_id": server_id,
        }

    stmt = (
        select(MinecraftWhitelist, User)
        .outerjoin(User, User.telegram_id == MinecraftWhitelist.user_id)
    )

    if query:
        pattern = f"%{query}%"
        stmt = stmt.where(
            or_(
                MinecraftWhitelist.nickname.ilike(pattern),
                User.first_name.ilike(pattern),
                User.last_name.ilike(pattern),
                User.barcode.ilike(pattern),
                User.academic_group.ilike(pattern),
                User.username.ilike(pattern),
            )
        )

    count_stmt = select(func.count()).select_from(stmt.subquery())
    total = (await session.execute(count_stmt)).scalar_one()

    stmt = stmt.order_by(MinecraftWhitelist.created_at.desc()).limit(limit).offset(offset)
    results = (await session.execute(stmt)).all()

    items = []
    for wl, user in results:
        items.append({
            "id": wl.id,
            "server_id": server_id or "northgrid-modded",
            "nickname": wl.nickname,
            "platform": "java",
            "is_active": wl.is_active,
            "user_id": wl.user_id,
            "created_at": wl.created_at,
            "student_name": f"{user.first_name or ''} {user.last_name or ''}".strip() if user else None,
            "barcode": user.barcode if user else None,
            "academic_group": user.academic_group if user else None,
            "username": user.username if user else None,
        })

    return {
        "items": items,
        "total": total,
        "limit": limit,
        "offset": offset,
        "server_id": server_id or "northgrid-modded",
    }


@minecraft_admin_router.post("/whitelist")
async def add_minecraft_whitelist(
    payload: MinecraftAdminWhitelistAddRequest,
    session: AsyncSession = Depends(get_db_session),
    admin: User = Depends(get_current_admin),
):
    clean_nick = payload.nickname.strip()
    user_id = admin.telegram_id
    if payload.barcode:
        bc_stmt = select(User).where(or_(User.barcode == payload.barcode, User.student_barcode == payload.barcode))
        linked_user = (await session.execute(bc_stmt)).scalar_one_or_none()
        if linked_user:
            user_id = linked_user.telegram_id

    if payload.server_id and payload.server_id != "northgrid-modded":
        dup_stmt = select(MinecraftServerAccess).where(
            MinecraftServerAccess.server_slug == payload.server_id,
            func.lower(MinecraftServerAccess.mc_nickname) == clean_nick.lower(),
            MinecraftServerAccess.status == "approved",
        )
        if (await session.execute(dup_stmt)).scalar_one_or_none():
            raise HTTPException(status_code=409, detail=f"Ник '{clean_nick}' уже есть в вайтлисте {payload.server_id}")

        existing_user_access = (
            await session.execute(
                select(MinecraftServerAccess).where(
                    MinecraftServerAccess.user_id == user_id,
                    MinecraftServerAccess.server_slug == payload.server_id,
                )
            )
        ).scalar_one_or_none()

        if existing_user_access:
            existing_user_access.mc_nickname = clean_nick
            existing_user_access.platform = payload.platform or "java"
            existing_user_access.status = "approved"
            existing_user_access.reviewed_by = admin.telegram_id
            entry = existing_user_access
        else:
            entry = MinecraftServerAccess(
                user_id=user_id,
                server_slug=payload.server_id,
                platform=payload.platform or "java",
                mc_nickname=clean_nick,
                status="approved",
                reviewed_by=admin.telegram_id,
            )
            session.add(entry)
        await session.commit()
        await session.refresh(entry)
        return {
            "status": "ok",
            "id": entry.id,
            "nickname": entry.mc_nickname,
            "server_id": entry.server_slug,
        }

    # Legacy / northgrid-modded
    stmt = select(MinecraftWhitelist).where(func.lower(MinecraftWhitelist.nickname) == clean_nick.lower())
    existing = (await session.execute(stmt)).scalar_one_or_none()
    if existing:
        raise HTTPException(status_code=409, detail=f"Ник '{clean_nick}' уже есть в вайтлисте")

    entry = MinecraftWhitelist(
        user_id=user_id,
        nickname=clean_nick,
        is_active=True,
    )
    session.add(entry)
    await session.commit()
    await session.refresh(entry)

    return {
        "status": "ok",
        "id": entry.id,
        "nickname": entry.nickname,
        "server_id": "northgrid-modded",
    }


@minecraft_admin_router.delete("/whitelist/{entry_id}")
async def remove_minecraft_whitelist(
    entry_id: int,
    server_id: Optional[str] = Query(None),
    session: AsyncSession = Depends(get_db_session),
    admin: User = Depends(get_current_admin),
):
    if server_id and server_id != "northgrid-modded":
        stmt = select(MinecraftServerAccess).where(
            MinecraftServerAccess.id == entry_id,
            MinecraftServerAccess.server_slug == server_id,
        )
        acc = (await session.execute(stmt)).scalar_one_or_none()
        if not acc:
            raise HTTPException(status_code=404, detail="Запись вайтлиста не найдена")
        nick = acc.mc_nickname
        await session.delete(acc)
        await session.commit()
        return {"status": "deleted", "nickname": nick, "server_id": server_id}

    stmt = select(MinecraftWhitelist).where(MinecraftWhitelist.id == entry_id)
    entry = (await session.execute(stmt)).scalar_one_or_none()
    if not entry:
        raise HTTPException(status_code=404, detail="Вайтлист запись не найдена")

    nick = entry.nickname
    await session.delete(entry)
    await session.commit()

    return {
        "status": "ok",
        "deleted_nickname": nick,
    }


# =========================================================================
# Player Profile & Nickname Router (/api/minecraft/profile)
# =========================================================================

mc_profile_router = APIRouter(prefix="/minecraft", tags=["Minecraft Player Profile"])


class MinecraftNicknameUpdateRequest(BaseModel):
    nickname: str = Field(..., min_length=3, max_length=16)


@mc_profile_router.get("/profile")
async def get_my_minecraft_profile(
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_db_session),
):
    wl = (
        await session.execute(select(MinecraftWhitelist).where(MinecraftWhitelist.user_id == current_user.telegram_id))
    ).scalar_one_or_none()
    banned = await is_ban_active(current_user, session)
    mc_uuid = generate_mc_uuid(current_user.telegram_id)
    server_online, primary_live, online_tg_ids, online_uuids = await get_live_server_state(session, _cache_get)
    is_player_online = current_user.telegram_id in online_tg_ids or mc_uuid.lower() in online_uuids
    return {
        "telegram_id": current_user.telegram_id,
        "username": current_user.username,
        "mc_nickname": current_user.minecraft_nickname or (wl.nickname if wl else None),
        "uuid": mc_uuid,
        "is_whitelisted": is_whitelist_active(current_user, wl),
        "is_banned": banned,
        "ban_reason": current_user.ban_reason if banned else None,
        "banned_until": current_user.banned_until.isoformat() if (banned and current_user.banned_until) else None,
        "is_online": is_player_online,
        "server_online": server_online,
        "server_tps": primary_live.get("tps") if primary_live else None,
    }


@mc_profile_router.patch("/profile/nickname")
async def update_my_minecraft_nickname(
    payload: MinecraftNicknameUpdateRequest,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_db_session),
):
    user = await set_mc_nickname(
        session=session,
        redis=runtime.redis,
        telegram_id=current_user.telegram_id,
        new_nickname=payload.nickname,
    )
    return {
        "status": "ok",
        "telegram_id": user.telegram_id,
        "mc_nickname": user.minecraft_nickname,
        "uuid": generate_mc_uuid(user.telegram_id),
        "message": "Никнейм обновлён и применится при следующем входе на сервер.",
    }


# =========================================================================
# Admin Player Access Management (/api/admin/minecraft/players)
# =========================================================================

class MinecraftAdminWhitelistToggleRequest(BaseModel):
    enabled: bool
    server_id: Optional[str] = None


class MinecraftAdminBanRequest(BaseModel):
    reason: Optional[str] = Field(None, max_length=255)
    duration_minutes: Optional[int] = Field(None, ge=1, le=525600)


def _admin_tag(admin: User) -> str:
    return f"@{admin.username}" if admin.username else (admin.first_name or str(admin.telegram_id))


@minecraft_admin_router.get("/players")
async def list_minecraft_players(
    server_id: Optional[str] = Query(None),
    query: Optional[str] = Query(None),
    limit: int = Query(50, ge=1, le=100),
    offset: int = Query(0, ge=0),
    session: AsyncSession = Depends(get_db_session),
    admin: User = Depends(get_current_admin),
):
    """Lists players with telegram_id, @username, mc_nickname, UUID, whitelist (isolated by server_id) & ban state."""
    use_per_server = bool(server_id and server_id != "northgrid-modded")
    stmt = (
        select(User, MinecraftWhitelist)
        .outerjoin(MinecraftWhitelist, MinecraftWhitelist.user_id == User.telegram_id)
    )

    if query and query.strip():
        q = query.strip()
        pattern = f"%{q.lstrip('@')}%"
        conditions = [
            User.username.ilike(pattern),
            User.minecraft_nickname.ilike(pattern),
            MinecraftWhitelist.nickname.ilike(pattern),
            User.first_name.ilike(pattern),
            User.last_name.ilike(pattern),
            User.barcode.ilike(pattern),
        ]
        if q.isdigit():
            conditions.append(User.telegram_id == int(q))
        stmt = stmt.where(or_(*conditions))

    total = (await session.execute(select(func.count()).select_from(stmt.subquery()))).scalar_one()
    stmt = stmt.order_by(User.updated_at.desc()).limit(limit).offset(offset)
    rows = (await session.execute(stmt)).all()

    per_server_access: dict[int, MinecraftServerAccess] = {}
    if use_per_server and rows:
        tg_ids = [u.telegram_id for u, _ in rows]
        acc_rows = (
            await session.execute(
                select(MinecraftServerAccess).where(
                    MinecraftServerAccess.server_slug == server_id,
                    MinecraftServerAccess.user_id.in_(tg_ids),
                )
            )
        ).scalars().all()
        per_server_access = {a.user_id: a for a in acc_rows}

    server_online, primary_live, online_tg_ids, online_uuids = await get_live_server_state(session, _cache_get)
    items = []
    for u, wl in rows:
        banned = await is_ban_active(u, session)
        mc_uuid = generate_mc_uuid(u.telegram_id)
        acc = per_server_access.get(u.telegram_id) if use_per_server else None
        is_wl = (acc is not None and acc.status == "approved") if use_per_server else is_whitelist_active(u, wl)
        nick = (acc.mc_nickname if acc else None) or u.minecraft_nickname or (wl.nickname if wl else None)
        items.append({
            "telegram_id": u.telegram_id,
            "username": u.username,
            "first_name": u.first_name,
            "last_name": u.last_name,
            "academic_group": u.academic_group,
            "mc_nickname": nick,
            "uuid": mc_uuid,
            "server_id": server_id or "northgrid-modded",
            "is_whitelisted": is_wl,
            "is_banned": banned,
            "ban_reason": u.ban_reason if banned else None,
            "banned_until": u.banned_until.isoformat() if (banned and u.banned_until) else None,
            "is_online": u.telegram_id in online_tg_ids or mc_uuid.lower() in online_uuids,
        })

    return {
        "items": items,
        "total": total,
        "limit": limit,
        "offset": offset,
        "server_id": server_id or "northgrid-modded",
        "server_online": server_online,
        "server_tps": primary_live.get("tps") if primary_live else None,
    }


@minecraft_admin_router.post("/players/{telegram_id}/whitelist")
async def admin_toggle_player_whitelist(
    telegram_id: int,
    payload: MinecraftAdminWhitelistToggleRequest,
    session: AsyncSession = Depends(get_db_session),
    admin: User = Depends(get_current_admin),
):
    if payload.server_id and payload.server_id != "northgrid-modded":
        user = (await session.execute(select(User).where(User.telegram_id == telegram_id))).scalar_one_or_none()
        if not user:
            raise HTTPException(status_code=404, detail="Пользователь не найден")

        acc = (
            await session.execute(
                select(MinecraftServerAccess).where(
                    MinecraftServerAccess.user_id == telegram_id,
                    MinecraftServerAccess.server_slug == payload.server_id,
                )
            )
        ).scalar_one_or_none()

        new_status = "approved" if payload.enabled else "rejected"
        if acc:
            acc.status = new_status
            acc.reviewed_by = admin.telegram_id
        else:
            nick = (user.minecraft_nickname or user.username or f"Player_{telegram_id}")[:32]
            acc = MinecraftServerAccess(
                user_id=telegram_id,
                server_slug=payload.server_id,
                platform="java",
                mc_nickname=nick,
                status=new_status,
                reviewed_by=admin.telegram_id,
            )
            session.add(acc)
        await session.commit()
        return {
            "status": "ok",
            "telegram_id": telegram_id,
            "server_id": payload.server_id,
            "is_whitelisted": payload.enabled,
        }

    user, sync_msg = await set_whitelist_status(session, telegram_id, payload.enabled)
    return {
        "status": "ok",
        "telegram_id": user.telegram_id,
        "server_id": "northgrid-modded",
        "is_whitelisted": user.is_whitelisted,
        "mod_sync": sync_msg,
    }


@minecraft_admin_router.post("/players/{telegram_id}/ban")
async def admin_ban_player(
    telegram_id: int,
    payload: MinecraftAdminBanRequest,
    session: AsyncSession = Depends(get_db_session),
    admin: User = Depends(get_current_admin),
):
    user, sync_msg = await ban_player(
        session=session,
        redis=runtime.redis,
        telegram_id=telegram_id,
        reason=payload.reason,
        duration_minutes=payload.duration_minutes,
        actor_tg_id=admin.telegram_id,
        actor_name=_admin_tag(admin),
    )
    return {
        "status": "ok",
        "telegram_id": user.telegram_id,
        "is_banned": user.is_banned,
        "ban_reason": user.ban_reason,
        "banned_until": user.banned_until.isoformat() if user.banned_until else None,
        "mod_sync": sync_msg,
    }


@minecraft_admin_router.post("/players/{telegram_id}/unban")
async def admin_unban_player(
    telegram_id: int,
    session: AsyncSession = Depends(get_db_session),
    admin: User = Depends(get_current_admin),
):
    user, sync_msg = await unban_player(
        session, telegram_id, actor_tg_id=admin.telegram_id, actor_name=_admin_tag(admin)
    )
    return {
        "status": "ok",
        "telegram_id": user.telegram_id,
        "is_banned": user.is_banned,
        "mod_sync": sync_msg,
    }


async def get_mc_chat_configs() -> dict[str, Optional[int]]:
    fallback_staff = settings.ADMIN_CHAT_ID or settings.HELPDESK_ADMIN_CHAT_ID or settings.STAFF_MAIN_CHAT_ID
    data: dict[str, Optional[int]] = {
        "server_chat_id": None,
        "staff_chat_id": fallback_staff,
    }
    raw = await _cache_get("mc:chat_configs")
    if raw:
        try:
            parsed = json.loads(raw)
            if "server_chat_id" in parsed:
                data["server_chat_id"] = int(parsed["server_chat_id"]) if parsed["server_chat_id"] is not None else None
            if "staff_chat_id" in parsed and parsed["staff_chat_id"] is not None:
                data["staff_chat_id"] = int(parsed["staff_chat_id"])
            elif "staff_chat_id" in parsed and parsed["staff_chat_id"] is None:
                data["staff_chat_id"] = None
        except Exception as exc:
            logger.warning("Failed to parse mc:chat_configs: %s", exc)
    return data


async def save_mc_chat_configs(
    server_chat_id: Optional[int],
    staff_chat_id: Optional[int],
) -> dict[str, Optional[int]]:
    data = {
        "server_chat_id": server_chat_id,
        "staff_chat_id": staff_chat_id,
    }
    await _cache_set("mc:chat_configs", json.dumps(data), ex=86400 * 365)
    return data


async def dispatch_server_chat_alert(
    event_type: str,
    server_id: Optional[str] = None,
    minutes: Optional[int] = None,
    custom_message: Optional[str] = None,
) -> tuple[bool, str]:
    configs = await get_mc_chat_configs()
    chat_id = configs.get("server_chat_id")
    if not chat_id:
        return False, "Чат сервера не настроен в конфигах Minecraft"
    if not runtime.bot:
        return False, "Telegram Bot runtime недоступен"

    server_name = settings.NORTHGRID_SERVERS.get(server_id or "", {}).get("name", server_id or "NorthGrid")
    if event_type == "crash":
        text = (
            f"🚨 <b>Сбой (краш) сервера {server_name}</b>\n\n"
            f"Сервер аварийно завершил работу и перезапускается. Если вход временно недоступен, подождите 1–2 минуты."
        )
    elif event_type == "restart":
        eta = f" через <b>{minutes} мин.</b>" if minutes else " в ближайшее время"
        text = (
            f"🔄 <b>Плановая перезагрузка сервера {server_name}</b>\n\n"
            f"Сервер будет перезагружен{eta}. Пожалуйста, завершите важные действия."
        )
    else:
        body = (custom_message or "").strip()
        if not body:
            return False, "Пустое сообщение"
        text = f"📢 <b>{server_name}:</b>\n{body}"

    try:
        await runtime.bot.send_message(chat_id=chat_id, text=text, parse_mode="HTML")
        return True, "Уведомление отправлено в чат сервера"
    except Exception as exc:
        logger.warning("Failed to send server chat alert to %s: %s", chat_id, exc)
        return False, f"Ошибка отправки в Telegram: {exc}"


class MinecraftChatConfigsRequest(BaseModel):
    server_chat_id: Optional[int] = None
    staff_chat_id: Optional[int] = None


class MinecraftServerNotifyRequest(BaseModel):
    event_type: str = Field(..., pattern="^(restart|crash|custom)$")
    server_id: Optional[str] = None
    minutes: Optional[int] = Field(None, ge=1, le=120)
    message: Optional[str] = Field(None, max_length=1000)


@minecraft_admin_router.get("/configs")
async def get_minecraft_admin_configs(
    admin: User = Depends(get_current_admin),
):
    return await get_mc_chat_configs()


@minecraft_admin_router.put("/configs")
async def update_minecraft_admin_configs(
    payload: MinecraftChatConfigsRequest,
    session: AsyncSession = Depends(get_db_session),
    admin: User = Depends(get_current_admin),
):
    saved = await save_mc_chat_configs(
        server_chat_id=payload.server_chat_id,
        staff_chat_id=payload.staff_chat_id,
    )
    from services.audit_service import log_audit_event

    actor_name = getattr(admin, "full_name", None) or (
        f"@{getattr(admin, 'username', None)}" if getattr(admin, "username", None) else str(admin.telegram_id)
    )
    await log_audit_event(
        session=session,
        category="admin",
        summary=f"⚙️ Обновлены конфиги чатов MC: server_chat={payload.server_chat_id}, staff_chat={payload.staff_chat_id}",
        actor_tg_id=admin.telegram_id,
        actor_name=actor_name,
        commit=True,
    )
    return saved


@minecraft_admin_router.post("/notify")
async def admin_notify_server_chat(
    payload: MinecraftServerNotifyRequest,
    session: AsyncSession = Depends(get_db_session),
    admin: User = Depends(get_current_admin),
):
    ok, msg = await dispatch_server_chat_alert(
        event_type=payload.event_type,
        server_id=payload.server_id,
        minutes=payload.minutes,
        custom_message=payload.message,
    )
    if not ok:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=msg)
    from services.audit_service import log_audit_event

    actor_name = getattr(admin, "full_name", None) or (
        f"@{getattr(admin, 'username', None)}" if getattr(admin, "username", None) else str(admin.telegram_id)
    )
    await log_audit_event(
        session=session,
        category="admin",
        summary=f"📢 Оповещение в чат сервера ({payload.event_type}): {payload.server_id or 'NorthGrid'}",
        actor_tg_id=admin.telegram_id,
        actor_name=actor_name,
        commit=True,
    )
    return {"status": "ok", "message": msg}


@mc_server_router.post("/notify")
async def server_mod_notify_chat(
    payload: MinecraftServerNotifyRequest,
    request: Request,
):
    _verify_mc_server_secret(request)
    ok, msg = await dispatch_server_chat_alert(
        event_type=payload.event_type,
        server_id=payload.server_id,
        minutes=payload.minutes,
        custom_message=payload.message,
    )
    return {"status": "ok" if ok else "skipped", "message": msg}


mc_v1_router = APIRouter(prefix="/v1/mc", tags=["Minecraft Multi-Server Auth"])


class McV1VerifyRequest(BaseModel):
    server_slug: str
    nickname: str
    uuid: str
    ip: str
    is_bedrock: bool = False
    xuid: Optional[str] = None


class McV1VerifyResponse(BaseModel):
    allow: bool
    code: str
    uuid: Optional[str] = None


@mc_v1_router.post("/verify", response_model=McV1VerifyResponse)
async def verify_v1_mc_login(
    payload: McV1VerifyRequest,
    x_internal_token: str = Header(..., alias="X-Internal-Token"),
    session: AsyncSession = Depends(get_db_session),
) -> McV1VerifyResponse:
    expected = (settings.MC_INTERNAL_TOKEN or "").strip()
    if not expected or not secrets.compare_digest(x_internal_token.strip(), expected):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Invalid internal token")

    stmt = (
        select(MinecraftServerAccess)
        .where(
            MinecraftServerAccess.server_slug == payload.server_slug.strip(),
            func.lower(MinecraftServerAccess.mc_nickname) == payload.nickname.strip().lower(),
        )
        .order_by((MinecraftServerAccess.status == "approved").desc(), MinecraftServerAccess.id.desc())
    )
    access = (await session.execute(stmt)).scalars().first()
    if not access or access.status != "approved":
        from services.audit_service import log_audit_event

        await log_audit_event(
            session=session,
            category="auth",
            summary=f"🚫 Отказ входа MC ({payload.server_slug}): {payload.nickname} (IP: {payload.ip}) — NOT_APPROVED",
            mc_nickname=payload.nickname.strip(),
            commit=True,
        )
        return McV1VerifyResponse(allow=False, code="NOT_APPROVED")

    user = (await session.execute(select(User).where(User.telegram_id == access.user_id))).scalar_one_or_none()
    effective_uuid = user.mc_uuid if (user and user.mc_uuid) else None
    if not effective_uuid:
        effective_uuid = offline_player_uuid(access.mc_nickname)
        if user:
            user.mc_uuid = effective_uuid
            await session.commit()

    if payload.is_bedrock and access.platform == "bedrock":
        from services.audit_service import log_audit_event

        await log_audit_event(
            session=session,
            category="auth",
            summary=f"🟢 Вход в MC ({payload.server_slug}): {access.mc_nickname} (IP: {payload.ip}, Bedrock)",
            actor_tg_id=access.user_id,
            mc_nickname=access.mc_nickname,
            commit=True,
        )
        return McV1VerifyResponse(allow=True, code="OK", uuid=effective_uuid)

    nick_lower = access.mc_nickname.lower()
    session_key = f"mc:session:{payload.server_slug}:{nick_lower}"
    active_ip = await _cache_get(session_key)
    if active_ip and active_ip == payload.ip:
        from services.audit_service import log_audit_event

        await log_audit_event(
            session=session,
            category="auth",
            summary=f"🟢 Вход в MC ({payload.server_slug}): {access.mc_nickname} (IP: {payload.ip}, Java 2FA)",
            actor_tg_id=access.user_id,
            mc_nickname=access.mc_nickname,
            commit=True,
        )
        return McV1VerifyResponse(allow=True, code="OK", uuid=effective_uuid)

    lock_key = f"mc:2fa_lock:{payload.server_slug}:{nick_lower}"
    if await _cache_set_nx(lock_key, "1", ex=30):
        await _cache_set(f"mc:pending_2fa:{payload.server_slug}:{nick_lower}", payload.ip, ex=300)
        from services.audit_service import log_audit_event

        await log_audit_event(
            session=session,
            category="auth",
            summary=f"🔐 Запрос 2FA ({payload.server_slug}): {access.mc_nickname} (IP: {payload.ip})",
            actor_tg_id=access.user_id,
            mc_nickname=access.mc_nickname,
            commit=True,
        )
        if runtime.bot is not None:
            from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

            server_name = settings.NORTHGRID_SERVERS.get(payload.server_slug, {}).get("name", payload.server_slug)
            kb = InlineKeyboardMarkup(
                inline_keyboard=[
                    [
                        InlineKeyboardButton(
                            text="✅ Разрешить вход",
                            callback_data=f"mc_2fa:allow:{payload.server_slug}:{nick_lower}",
                        ),
                        InlineKeyboardButton(
                            text="🚫 Это не я",
                            callback_data=f"mc_2fa:deny:{payload.server_slug}:{nick_lower}",
                        ),
                    ]
                ]
            )
            try:
                await runtime.bot.send_message(
                    chat_id=access.user_id,
                    text=(
                        f"🔐 <b>Подтверждение входа (2FA)</b>\n\n"
                        f"• Сервер: <b>{server_name}</b>\n"
                        f"• Никнейм: <code>{access.mc_nickname}</code>\n"
                        f"• IP-адрес: <code>{payload.ip}</code>\n\n"
                        f"Разрешить вход с этого IP на 6 часов?"
                    ),
                    parse_mode="HTML",
                    reply_markup=kb,
                )
            except Exception as exc:
                logger.warning("Failed to send 2FA prompt to %s: %s", access.user_id, exc)

    return McV1VerifyResponse(allow=False, code="REQUIRE_2FA")


