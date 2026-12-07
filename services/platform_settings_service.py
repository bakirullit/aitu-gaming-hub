import json
import logging
from typing import Any

from common.config import settings

logger = logging.getLogger("services.platform_settings")

SETTINGS_REDIS_KEY = "club:platform_settings"

DEFAULT_SETTINGS: dict[str, Any] = {
    "club_name": "AITU Gaming Hub",
    "bot_username": getattr(settings, "BOT_USERNAME", "aitu_gaming_bot"),
    "channel_url": "https://t.me/aitu_gaming",
    "discord_url": "https://discord.gg/aitu-gaming",
    "support_chat_url": "https://t.me/aitu_gaming_help",
    "minecraft_server_host": getattr(settings, "MINECRAFT_SERVER_IP", "mc.aitu-gaming.y-not-devs.com:25565"),
    "minecraft_version": getattr(settings, "MINECRAFT_SERVER_VERSION", "Create 1.21.1 NeoForge"),
    "otp_bypass_enabled": False,
    "maintenance_mode": False,
    "registration_open": True,
}

_memory_settings: dict[str, Any] = {}


async def get_platform_settings(redis: Any = None) -> dict[str, Any]:
    current = dict(DEFAULT_SETTINGS)
    if _memory_settings:
        current.update(_memory_settings)
    if redis is not None:
        try:
            cached = await redis.get(SETTINGS_REDIS_KEY)
            if cached:
                current.update(json.loads(cached))
        except Exception as exc:
            logger.warning("Could not load settings from Redis: %s", exc)
    return current


async def save_platform_settings(updates: dict[str, Any], redis: Any = None) -> dict[str, Any]:
    current = await get_platform_settings(redis)
    current.update(updates)
    _memory_settings.clear()
    _memory_settings.update(current)
    if redis is not None:
        try:
            await redis.set(SETTINGS_REDIS_KEY, json.dumps(current))
        except Exception as exc:
            logger.warning("Could not save settings to Redis: %s", exc)
    return current

