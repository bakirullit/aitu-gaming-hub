from typing import Any
from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from common.models.user import User
from core.lifespan import runtime
from services.platform_settings_service import (
    DEFAULT_SETTINGS,
    SETTINGS_REDIS_KEY,
    get_platform_settings as load_platform_settings,
    save_platform_settings,
)
from web.api.dependencies import get_current_admin, get_db_session

settings_admin_router = APIRouter(prefix="/settings", tags=["Admin Settings"])


class SettingsUpdateRequest(BaseModel):
    club_name: str | None = None
    bot_username: str | None = None
    channel_url: str | None = None
    discord_url: str | None = None
    support_chat_url: str | None = None
    minecraft_server_host: str | None = None
    minecraft_version: str | None = None
    otp_bypass_enabled: bool | None = None
    maintenance_mode: bool | None = None
    registration_open: bool | None = None


@settings_admin_router.get("")
async def get_platform_settings(
    session: AsyncSession = Depends(get_db_session),
    admin: User = Depends(get_current_admin),
) -> dict[str, Any]:
    return await load_platform_settings(runtime.redis)


@settings_admin_router.post("")
async def update_platform_settings(
    payload: SettingsUpdateRequest,
    session: AsyncSession = Depends(get_db_session),
    admin: User = Depends(get_current_admin),
) -> dict[str, Any]:
    updates = payload.model_dump(exclude_unset=True)
    current = await save_platform_settings(updates, runtime.redis)

    return {
        "status": "ok",
        "settings": current,
    }
