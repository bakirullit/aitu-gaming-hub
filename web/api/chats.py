import logging
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from common.dtos.web import (
    InviteLinkRequest,
    InviteLinkResponse,
    TelegramChatResponse,
)
from common.models.user import User
from core.lifespan import runtime
from services.chat_service import ChatService
from web.api.dependencies import get_current_admin, get_db_session

logger = logging.getLogger("web.api.chats")

chats_router = APIRouter(prefix="/chats", tags=["Chats"])


@chats_router.get("", response_model=list[TelegramChatResponse])
async def list_chats(
    active_only: bool = Query(True, description="Filter only currently active chats"),
    session: AsyncSession = Depends(get_db_session),
    admin: User = Depends(get_current_admin),
) -> list[TelegramChatResponse]:
    """Returns all identified Telegram chats tracked by the bot."""
    service = ChatService(session=session)
    chats = await service.get_all(active_only=active_only)
    return [TelegramChatResponse.model_validate(c) for c in chats]


@chats_router.post("/{chat_id}/sync", response_model=TelegramChatResponse)
async def sync_chat(
    chat_id: int,
    session: AsyncSession = Depends(get_db_session),
    admin: User = Depends(get_current_admin),
) -> TelegramChatResponse:
    """Manually refreshes chat title, username, member count, and bot permissions from Telegram API."""
    if not runtime.bot:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Telegram Bot runtime instance is not available",
        )
    service = ChatService(session=session)
    chat = await service.sync_chat_metadata(bot=runtime.bot, chat_id=chat_id)
    return TelegramChatResponse.model_validate(chat)


@chats_router.post("/{chat_id}/invite-link", response_model=InviteLinkResponse)
async def create_chat_invite_link(
    chat_id: int,
    payload: InviteLinkRequest | None = None,
    session: AsyncSession = Depends(get_db_session),
    admin: User = Depends(get_current_admin),
) -> InviteLinkResponse:
    """Generates a new Telegram invite link for this chat if bot has can_invite_users permission."""
    if not runtime.bot:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Telegram Bot runtime instance is not available",
        )
    service = ChatService(session=session)
    name = payload.name if payload else None
    expire_date = payload.expire_date if payload else None
    member_limit = payload.member_limit if payload else None

    link = await service.create_invite_link(
        bot=runtime.bot,
        chat_id=chat_id,
        name=name,
        expire_date=expire_date,
        member_limit=member_limit,
    )
    return InviteLinkResponse(invite_link=link)


from pydantic import BaseModel


class SystemChatsUpdateRequest(BaseModel):
    smm_chat_id: int | None = None
    managers_chat_id: int | None = None
    staff_main_chat_id: int | None = None
    administration_chat_id: int | None = None


@chats_router.get("/system-bindings")
async def get_system_chats(
    session: AsyncSession = Depends(get_db_session),
    admin: User = Depends(get_current_admin),
):
    """Returns official system chat mappings (smm-chat, managers-chat, staff-main-chat, administration-chat)."""
    service = ChatService(session=session)
    return await service.get_system_chat_bindings(redis_client=runtime.redis)


@chats_router.post("/system-bindings")
async def update_system_chats(
    payload: SystemChatsUpdateRequest,
    session: AsyncSession = Depends(get_db_session),
    admin: User = Depends(get_current_admin),
):
    """Updates official system chat assignments."""
    service = ChatService(session=session)
    updated = await service.set_system_chat_bindings(
        smm_chat_id=payload.smm_chat_id,
        managers_chat_id=payload.managers_chat_id,
        staff_main_chat_id=payload.staff_main_chat_id,
        administration_chat_id=payload.administration_chat_id,
        redis_client=runtime.redis,
    )
    return {"status": "ok", "bindings": updated}

