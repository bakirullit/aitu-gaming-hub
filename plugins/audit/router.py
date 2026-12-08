import logging
from aiogram import F, Router
from aiogram.filters import Command
from aiogram.types import BufferedInputFile, CallbackQuery, Message
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from common.models.user import User
from core.context import CoreContext
from core.docker_logs import DockerSocketUnavailableError, fetch_container_logs
from plugins.audit.screens import (
    get_audit_feed_screen,
    get_audit_home_screen,
    get_docker_containers_screen,
    get_docker_logs_screen,
)
from services.audit_service import query_audit_logs

logger = logging.getLogger("plugins.audit.router")

FILTER_CATEGORIES = {
    "all": None,
    "registration": ["registration"],
    "nickname": ["nickname"],
    "wl_auth": ["whitelist", "auth"],
    "admin": ["admin"],
}


def setup_audit_routes(core: CoreContext) -> Router:
    router = Router(name="audit_router")

    async def _is_admin(user_id: int, session: AsyncSession) -> bool:
        user = (await session.execute(select(User).where(User.telegram_id == user_id))).scalar_one_or_none()
        return bool(user and user.is_admin)

    @router.message(Command("audit", "logs"))
    async def cmd_audit_home(message: Message, session: AsyncSession) -> None:
        if not await _is_admin(message.from_user.id, session):
            await message.answer("⛔ Доступ к журналу аудита разрешён только администраторам.")
            return
        screen = get_audit_home_screen()
        await core.navigator.render(
            user_id=message.from_user.id,
            chat_id=message.chat.id,
            screen=screen,
            screen_id="audit:home",
            push_to_history=True,
        )

    @router.callback_query(F.data == "nav:audit")
    async def cb_audit_home(callback: CallbackQuery, session: AsyncSession) -> None:
        if not await _is_admin(callback.from_user.id, session):
            await callback.answer("⛔ Недостаточно прав для просмотра журнала", show_alert=True)
            return
        screen = get_audit_home_screen()
        await core.navigator.render(
            user_id=callback.from_user.id,
            chat_id=callback.message.chat.id,
            screen=screen,
            screen_id="audit:home",
            push_to_history=True,
        )
        await callback.answer()

    @router.callback_query(F.data == "audit:noop")
    async def cb_audit_noop(callback: CallbackQuery) -> None:
        await callback.answer()

    @router.callback_query(F.data.startswith("audit:feed:"))
    async def cb_audit_feed(callback: CallbackQuery, session: AsyncSession) -> None:
        if not await _is_admin(callback.from_user.id, session):
            await callback.answer("⛔ Недостаточно прав для просмотра журнала", show_alert=True)
            return

        parts = callback.data.split(":")
        filter_key = parts[2] if len(parts) > 2 else "all"
        page = int(parts[3]) if len(parts) > 3 and parts[3].isdigit() else 0
        page_size = 8

        categories = FILTER_CATEGORIES.get(filter_key)
        rows, total = await query_audit_logs(
            session=session,
            categories=categories,
            limit=page_size,
            offset=page * page_size,
        )
        screen = get_audit_feed_screen(
            filter_key=filter_key,
            logs=rows,
            page=page,
            total=total,
            page_size=page_size,
        )
        await core.navigator.render(
            user_id=callback.from_user.id,
            chat_id=callback.message.chat.id,
            screen=screen,
            screen_id=f"audit:feed:{filter_key}:{page}",
            push_to_history=False,
        )
        await callback.answer()

    @router.callback_query(F.data == "audit:docker:menu")
    async def cb_docker_menu(callback: CallbackQuery, session: AsyncSession) -> None:
        if not await _is_admin(callback.from_user.id, session):
            await callback.answer("⛔ Недостаточно прав для просмотра логов Docker", show_alert=True)
            return
        screen = get_docker_containers_screen()
        await core.navigator.render(
            user_id=callback.from_user.id,
            chat_id=callback.message.chat.id,
            screen=screen,
            screen_id="audit:docker:menu",
            push_to_history=True,
        )
        await callback.answer()

    @router.callback_query(F.data.startswith("audit:docker:view:"))
    async def cb_docker_view(callback: CallbackQuery, session: AsyncSession) -> None:
        if not await _is_admin(callback.from_user.id, session):
            await callback.answer("⛔ Недостаточно прав для просмотра логов Docker", show_alert=True)
            return

        _, _, _, alias, mode = callback.data.split(":", 4)
        if mode not in {"all", "errors", "api"}:
            mode = "all"

        try:
            log_text = await fetch_container_logs(alias=alias, mode=mode, tail=50)
        except DockerSocketUnavailableError as exc:
            log_text = str(exc)
        except Exception as exc:
            logger.warning("Failed to fetch docker logs for %s: %s", alias, exc)
            log_text = f"Ошибка чтения логов контейнера '{alias}': {exc}"

        screen = get_docker_logs_screen(alias=alias, mode=mode, log_text=log_text)
        await core.navigator.render(
            user_id=callback.from_user.id,
            chat_id=callback.message.chat.id,
            screen=screen,
            screen_id=f"audit:docker:view:{alias}:{mode}",
            push_to_history=False,
        )
        await callback.answer()

    @router.callback_query(F.data.startswith("audit:docker:dl:"))
    async def cb_docker_download(callback: CallbackQuery, session: AsyncSession) -> None:
        if not await _is_admin(callback.from_user.id, session):
            await callback.answer("⛔ Недостаточно прав для скачивания логов", show_alert=True)
            return

        _, _, _, alias, mode = callback.data.split(":", 4)
        if mode not in {"all", "errors", "api"}:
            mode = "all"

        try:
            log_text = await fetch_container_logs(alias=alias, mode=mode, tail=1000)
        except Exception as exc:
            await callback.answer(f"⚠️ {exc}", show_alert=True)
            return

        data = (log_text or "Логи отсутствуют.").encode("utf-8")
        doc = BufferedInputFile(data, filename=f"{alias}_{mode}.log")
        await callback.message.answer_document(doc, caption=f"🐳 Логи контейнера {alias} ({mode}, tail=1000)")
        await callback.answer("Файл отправлен")

    return router

