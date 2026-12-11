import logging
from typing import Any, Optional

import httpx

from common.config import settings

logger = logging.getLogger("services.minecraft_mod_client")


def _get_mod_api_config() -> tuple[str, str]:
    url = (settings.MINECRAFT_MOD_API_URL or settings.MC_SERVER_API_URL or "").strip().rstrip("/")
    secret = (settings.MINECRAFT_MOD_API_SECRET or settings.MC_SERVER_API_SECRET or "").strip()
    return url, secret


async def _post_mod_endpoint(path: str, payload: dict[str, Any]) -> tuple[bool, str]:
    base_url, secret = _get_mod_api_config()
    if not base_url or not secret:
        return False, "Mod HTTP API is not configured"

    headers = {
        "Authorization": f"Bearer {secret}",
        "X-Server-Secret": secret,
        "Content-Type": "application/json",
    }
    try:
        async with httpx.AsyncClient(timeout=3.0) as client:
            resp = await client.post(f"{base_url}{path}", json=payload, headers=headers)
            if 200 <= resp.status_code < 300:
                return True, "OK"
            logger.warning("Mod HTTP API %s returned %s: %s", path, resp.status_code, resp.text[:200])
            return False, f"HTTP {resp.status_code}"
    except Exception as exc:
        logger.warning("Mod HTTP API %s unreachable: %s", path, exc)
        return False, str(exc)


async def push_whitelist(
    telegram_id: int,
    uuid_str: str,
    mc_nickname: Optional[str],
    whitelisted: bool,
) -> tuple[bool, str]:
    return await _post_mod_endpoint(
        "/internal/whitelist",
        {
            "telegram_id": telegram_id,
            "uuid": uuid_str,
            "mc_nickname": mc_nickname,
            "whitelisted": whitelisted,
        },
    )


async def push_ban(
    telegram_id: int,
    uuid_str: str,
    mc_nickname: Optional[str],
    reason: str,
    banned_until: Optional[str],
) -> tuple[bool, str]:
    return await _post_mod_endpoint(
        "/internal/ban",
        {
            "telegram_id": telegram_id,
            "uuid": uuid_str,
            "mc_nickname": mc_nickname,
            "reason": reason,
            "banned_until": banned_until,
        },
    )


async def push_unban(telegram_id: int, uuid_str: str) -> tuple[bool, str]:
    return await _post_mod_endpoint(
        "/internal/unban",
        {
            "telegram_id": telegram_id,
            "uuid": uuid_str,
        },
    )


async def push_kick(
    telegram_id: int,
    uuid_str: str,
    reason: str,
) -> tuple[bool, str]:
    return await _post_mod_endpoint(
        "/internal/kick",
        {
            "telegram_id": telegram_id,
            "uuid": uuid_str,
            "reason": reason,
        },
    )



async def push_message(
    telegram_id: Optional[int],
    uuid_str: str,
    mc_nickname: Optional[str],
    message: str,
    sender: str = "AITU Gaming Hub",
) -> tuple[bool, str]:
    """Delivers a private chat message to an online player.

    Contract: POST {MC_SERVER_API_URL}/internal/message, see README.md.
    "HTTP 404" means the server plugin/mod does not implement it yet.
    """
    return await _post_mod_endpoint(
        "/internal/message",
        {
            "telegram_id": telegram_id,
            "uuid": uuid_str,
            "mc_nickname": mc_nickname,
            "message": message[:256],
            "sender": sender[:64],
        },
    )
