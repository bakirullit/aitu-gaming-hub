import json
import logging
import re
import secrets
from aiogram import F, Router
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup, KeyboardButton, Message, ReplyKeyboardMarkup, ReplyKeyboardRemove
from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from common.config import settings
from common.models.minecraft import (
    MinecraftFriendRequest,
    MinecraftFriendship,
    MinecraftSession,
    MinecraftWhitelist,
)
from common.models.user import User
from core.context import CoreContext
from plugins.minecraft.screens import (
    get_minecraft_add_friend_prompt_screen,
    get_minecraft_channel_screen,
    get_minecraft_code_screen,
    get_minecraft_friend_requests_screen,
    get_minecraft_friends_hub_screen,
    get_minecraft_friends_list_screen,
    get_minecraft_home_screen,
    get_minecraft_profile_screen,
    get_minecraft_prompt_nickname_screen,
    get_minecraft_servers_screen,
    get_nickname_prompt_screen,
    get_rules_screen,
    get_whitelist_success_screen,
    ENABLE_MINECRAFT_FRIENDS,
    ENABLE_MINECRAFT_COPY_IP,
)

logger = logging.getLogger("plugins.minecraft.router")

router = Router(name="minecraft_router")


class MinecraftProfileSG(StatesGroup):
    waiting_for_nickname = State()
    waiting_for_friend_tag = State()
    waiting_for_server_platform = State()
    waiting_for_server_nick = State()


class MinecraftRegSG(StatesGroup):
    full_name = State()
    phone = State()
    mc_nickname = State()


# Aliases for backward compatibility and specification conformance
ChangeMinecraftNick = MinecraftProfileSG.waiting_for_nickname


class MinecraftStates(StatesGroup):
    waiting_nickname = MinecraftProfileSG.waiting_for_nickname


def setup_minecraft_routes(core: CoreContext) -> Router:
    """Configures and binds core dependencies to the Minecraft Discipline Hub router."""

    async def _get_user_and_nick(user_id: int, session: AsyncSession) -> tuple[User | None, str | None]:
        user_stmt = select(User).where(User.telegram_id == user_id)
        user = (await session.execute(user_stmt)).scalar_one_or_none()
        if user and not user.minecraft_nickname and user.username:
            from services.minecraft_access_service import derive_unique_mc_nickname

            derived = await derive_unique_mc_nickname(session, user.username, user_id)
            if derived:
                user.minecraft_nickname = derived
                await session.commit()

        wl_stmt = select(MinecraftWhitelist).where(MinecraftWhitelist.user_id == user_id)
        wl = (await session.execute(wl_stmt)).scalar_one_or_none()
        nick = user.minecraft_nickname if (user and user.minecraft_nickname) else (wl.nickname if (wl and wl.is_active) else None)
        return user, nick

    async def render_minecraft_home(user_id: int, chat_id: int, payload: dict) -> any:
        async with core.db_session_factory() as session:
            _, linked_nick = await _get_user_and_nick(user_id, session)
            return get_minecraft_home_screen(
                linked_nick=linked_nick,
                online=settings.MINECRAFT_DEFAULT_ONLINE,
                max_players=settings.MINECRAFT_MAX_PLAYERS,
                server_ip=settings.MINECRAFT_SERVER_IP,
            )

    core.navigator.register_screen_renderer("minecraft:home", render_minecraft_home)  # type: ignore

    # --------------------------------------------------------------------------
    # 1. Main Hub Entry Point (nav:minecraft, /minecraft)
    # --------------------------------------------------------------------------
    @router.callback_query(F.data.in_(["nav:minecraft", "mc:home"]))
    async def cb_minecraft_home(callback: CallbackQuery, session: AsyncSession, state: FSMContext) -> None:
        await state.clear()
        user_id = callback.from_user.id
        chat_id = callback.message.chat.id

        from common.models.minecraft import MinecraftServerAccess

        user, linked_nick = await _get_user_and_nick(user_id, session)
        if user and user.is_banned:
            reason = f"\nПричина: {user.ban_reason}" if user.ban_reason else ""
            await callback.answer(
                f"⛔ Ваш доступ к Minecraft заблокирован.{reason}",
                show_alert=True,
            )
            return

        has_access = False
        if user:
            acc = (
                await session.execute(
                    select(MinecraftServerAccess.id).where(MinecraftServerAccess.user_id == user_id)
                )
            ).first()
            has_access = acc is not None

        if not user or not has_access or not linked_nick:
            await state.set_state(MinecraftRegSG.full_name)
            await callback.message.answer(
                "🎮 <b>Регистрация в NorthGrid Minecraft</b>\n\n"
                "Шаг 1/3: Введите ваше <b>ФИО</b> (минимум 2 слова):",
                parse_mode="HTML",
                reply_markup=ReplyKeyboardRemove(),
            )
            await callback.answer()
            return

        screen = get_minecraft_home_screen(
            linked_nick=linked_nick,
            online=settings.MINECRAFT_DEFAULT_ONLINE,
            max_players=settings.MINECRAFT_MAX_PLAYERS,
            server_ip=settings.MINECRAFT_SERVER_IP,
        )
        await core.navigator.render(
            user_id=user_id,
            chat_id=chat_id,
            screen=screen,
            screen_id="minecraft:home",
            push_to_history=True,
        )
        await callback.answer()

    @router.message(Command("minecraft"))
    async def cmd_minecraft_home(message: Message, session: AsyncSession, state: FSMContext) -> None:
        await state.clear()
        user_id = message.from_user.id
        chat_id = message.chat.id

        from common.models.minecraft import MinecraftServerAccess

        user, linked_nick = await _get_user_and_nick(user_id, session)
        if user and user.is_banned:
            reason = f" Причина: {user.ban_reason}" if user.ban_reason else ""
            await message.answer(f"⛔ Ваш доступ к Minecraft заблокирован.{reason}")
            return

        has_access = False
        if user:
            acc = (
                await session.execute(
                    select(MinecraftServerAccess.id).where(MinecraftServerAccess.user_id == user_id)
                )
            ).first()
            has_access = acc is not None

        if not user or not has_access or not linked_nick:
            await state.set_state(MinecraftRegSG.full_name)
            await message.answer(
                "🎮 <b>Регистрация в NorthGrid Minecraft</b>\n\n"
                "Шаг 1/3: Введите ваше <b>ФИО</b> (минимум 2 слова):",
                parse_mode="HTML",
                reply_markup=ReplyKeyboardRemove(),
            )
            return

        screen = get_minecraft_home_screen(
            linked_nick=linked_nick,
            online=settings.MINECRAFT_DEFAULT_ONLINE,
            max_players=settings.MINECRAFT_MAX_PLAYERS,
            server_ip=settings.MINECRAFT_SERVER_IP,
        )
        await core.navigator.render(
            user_id=user_id,
            chat_id=chat_id,
            screen=screen,
            screen_id="minecraft:home",
            push_to_history=True,
        )

    @router.message(MinecraftRegSG.full_name)
    async def mc_reg_full_name(message: Message, state: FSMContext) -> None:
        full_name = (message.text or "").strip()
        if len(full_name.split()) < 2:
            await message.answer("❌ Введите минимум 2 слова (Имя и Фамилия):")
            return

        await state.update_data(full_name=full_name[:255])
        await state.set_state(MinecraftRegSG.phone)
        kb = ReplyKeyboardMarkup(
            keyboard=[[KeyboardButton(text="📱 Поделиться номером", request_contact=True)]],
            resize_keyboard=True,
            one_time_keyboard=True,
        )
        await message.answer(
            "Шаг 2/3: Нажмите кнопку <b>«📱 Поделиться номером»</b> для автоматического вайтлиста или введите номер телефона текстом:",
            parse_mode="HTML",
            reply_markup=kb,
        )

    @router.message(MinecraftRegSG.phone)
    async def mc_reg_phone(message: Message, state: FSMContext) -> None:
        is_phone_shared = False
        if message.contact is not None:
            phone = (message.contact.phone_number or "").strip()
            if message.contact.user_id == message.from_user.id:
                is_phone_shared = True
        else:
            phone = (message.text or "").strip()

        if len(phone) < 6:
            await message.answer("❌ Введите корректный номер телефона или нажмите «📱 Поделиться номером»:")
            return

        await state.update_data(phone=phone[:32], is_phone_shared=is_phone_shared)
        await state.set_state(MinecraftRegSG.mc_nickname)
        await message.answer(
            "Шаг 3/3: Введите ваш <b>Minecraft никнейм</b> (3–16 символов: латиница, цифры и _):",
            parse_mode="HTML",
            reply_markup=ReplyKeyboardRemove(),
        )

    @router.message(MinecraftRegSG.mc_nickname)
    async def mc_reg_nickname(message: Message, state: FSMContext, session: AsyncSession) -> None:
        from common.models.minecraft import MinecraftServerAccess, offline_player_uuid

        raw_nick = (message.text or "").strip()
        if not re.fullmatch(r"^[a-zA-Z0-9_]{3,16}$", raw_nick):
            await message.answer("❌ Неверный формат ника. Используйте 3–16 символов: латиница, цифры и _.")
            return

        user_id = message.from_user.id
        dup_user = (
            await session.execute(
                select(User.telegram_id).where(
                    func.lower(User.minecraft_nickname) == raw_nick.lower(),
                    User.telegram_id != user_id,
                )
            )
        ).scalar_one_or_none()
        dup_acc = (
            await session.execute(
                select(MinecraftServerAccess.user_id).where(
                    func.lower(MinecraftServerAccess.mc_nickname) == raw_nick.lower(),
                    MinecraftServerAccess.user_id != user_id,
                )
            )
        ).scalars().first()
        if dup_user is not None or dup_acc is not None:
            await message.answer(f"❌ Никнейм <code>{raw_nick}</code> уже занят другим игроком. Введите другой:", parse_mode="HTML")
            return

        data = await state.get_data()
        full_name = data.get("full_name", "")
        phone = data.get("phone", "")
        is_phone_shared = bool(data.get("is_phone_shared", False))

        parts = full_name.split(maxsplit=1)
        first_name = parts[0] if parts else ""
        last_name = parts[1] if len(parts) > 1 else ""

        user = (await session.execute(select(User).where(User.telegram_id == user_id))).scalar_one_or_none()
        if user:
            user.full_name = full_name
            user.first_name = first_name or user.first_name
            user.last_name = last_name or user.last_name
            user.phone_number = phone
            user.minecraft_nickname = raw_nick
            user.is_phone_shared = is_phone_shared
            if not user.mc_uuid:
                user.mc_uuid = offline_player_uuid(raw_nick)
            if is_phone_shared:
                user.is_whitelisted = True
        else:
            user = User(
                telegram_id=user_id,
                username=message.from_user.username,
                full_name=full_name,
                first_name=first_name,
                last_name=last_name,
                phone_number=phone,
                minecraft_nickname=raw_nick,
                mc_uuid=offline_player_uuid(raw_nick),
                is_phone_shared=is_phone_shared,
                is_whitelisted=is_phone_shared,
                role="guest",
                is_verified=False,
            )
            session.add(user)
            await session.flush()

        target_status = "approved" if is_phone_shared else "pending"
        for slug in ("northgrid-vanilla", "northgrid-modded"):
            acc = (
                await session.execute(
                    select(MinecraftServerAccess).where(
                        MinecraftServerAccess.user_id == user_id,
                        MinecraftServerAccess.server_slug == slug,
                    )
                )
            ).scalar_one_or_none()
            if acc:
                acc.mc_nickname = raw_nick
                acc.status = target_status
            else:
                session.add(
                    MinecraftServerAccess(
                        user_id=user_id,
                        server_slug=slug,
                        platform="java",
                        mc_nickname=raw_nick,
                        status=target_status,
                    )
                )

        await session.commit()
        await state.clear()

        if is_phone_shared:
            await message.answer(
                "✅ <b>Вы автоматически добавлены в вайтлист обоих серверов NorthGrid!</b>",
                parse_mode="HTML",
            )
        else:
            await message.answer(
                "⏳ <b>Заявка отправлена, ожидайте подтверждения администратора.</b>",
                parse_mode="HTML",
            )
            from web.api.minecraft import get_mc_chat_configs

            configs = await get_mc_chat_configs()
            admin_chat_id = (
                configs.get("staff_chat_id")
                or settings.ADMIN_CHAT_ID
                or settings.HELPDESK_ADMIN_CHAT_ID
                or settings.STAFF_MAIN_CHAT_ID
            )
            if admin_chat_id and core.bot:
                admin_kb = InlineKeyboardMarkup(
                    inline_keyboard=[
                        [
                            InlineKeyboardButton(text="✅ Одобрить", callback_data=f"mc_wl:approve_user:{user_id}"),
                            InlineKeyboardButton(text="❌ Отклонить", callback_data=f"mc_wl:reject_user:{user_id}"),
                        ]
                    ]
                )
                try:
                    await core.bot.send_message(
                        chat_id=admin_chat_id,
                        text=(
                            f"📥 <b>Новая заявка в вайтлист NorthGrid</b>\n\n"
                            f"• ФИО: <b>{full_name}</b>\n"
                            f"• Телефон: <code>{phone}</code> (введён вручную)\n"
                            f"• Никнейм: <code>{raw_nick}</code>\n"
                            f"• Telegram: @{message.from_user.username or '—'} (<code>{user_id}</code>)"
                        ),
                        parse_mode="HTML",
                        reply_markup=admin_kb,
                    )
                except Exception as exc:
                    logger.warning(f"Failed to send registration card to admin chat: {exc}")

        screen = get_minecraft_home_screen(
            linked_nick=raw_nick,
            online=settings.MINECRAFT_DEFAULT_ONLINE,
            max_players=settings.MINECRAFT_MAX_PLAYERS,
            server_ip=settings.MINECRAFT_SERVER_IP,
        )
        await core.navigator.render(
            user_id=user_id,
            chat_id=message.chat.id,
            screen=screen,
            screen_id="minecraft:home",
            push_to_history=True,
        )

    @router.callback_query(F.data.startswith("mc:srv:"))
    async def cb_mc_server_card(callback: CallbackQuery, session: AsyncSession) -> None:
        server_slug = callback.data.split(":", 2)[2]
        from common.models.minecraft import MinecraftServerAccess
        from plugins.minecraft.screens import get_minecraft_server_card_screen

        acc = (
            await session.execute(
                select(MinecraftServerAccess).where(
                    MinecraftServerAccess.user_id == callback.from_user.id,
                    MinecraftServerAccess.server_slug == server_slug,
                )
            )
        ).scalar_one_or_none()
        screen = get_minecraft_server_card_screen(server_slug, acc.status if acc else None)
        await core.navigator.render(
            user_id=callback.from_user.id,
            chat_id=callback.message.chat.id,
            screen=screen,
            screen_id=f"minecraft:srv:{server_slug}",
            push_to_history=True,
        )
        await callback.answer()

    # --------------------------------------------------------------------------
    # 2. Submodule A: 🌐 Сервера (cb_mc_servers)
    # --------------------------------------------------------------------------
    @router.callback_query(F.data.in_(["cb_mc_servers", "mc:servers", "mc:status"]))
    async def cb_mc_servers(callback: CallbackQuery) -> None:
        user_id = callback.from_user.id
        chat_id = callback.message.chat.id

        online = settings.MINECRAFT_DEFAULT_ONLINE
        max_players = settings.MINECRAFT_MAX_PLAYERS

        screen = get_minecraft_servers_screen(
            server_name=settings.MINECRAFT_SERVER_NAME,
            version=settings.MINECRAFT_SERVER_VERSION,
            online=online,
            max_players=max_players,
            address=settings.MINECRAFT_SERVER_IP,
            motd=settings.MINECRAFT_SERVER_MOTD,
            modpack_url=settings.MINECRAFT_MODPACK_URL,
        )
        await core.navigator.render(
            user_id=user_id,
            chat_id=chat_id,
            screen=screen,
            screen_id="minecraft:servers",
            push_to_history=True,
        )
        await callback.answer()

    if ENABLE_MINECRAFT_COPY_IP:
        @router.callback_query(F.data == "mc:copy_ip")
        async def cb_mc_copy_ip(callback: CallbackQuery) -> None:
            await callback.answer(
                f"📋 IP адрес сервера:\n{settings.MINECRAFT_SERVER_IP}",
                show_alert=True,
            )

    # --------------------------------------------------------------------------
    # 3. Submodule B: 👤 Профиль игрока (cb_mc_profile)
    # --------------------------------------------------------------------------
    @router.callback_query(F.data.in_(["cb_mc_profile", "mc:profile"]))
    async def cb_mc_profile(callback: CallbackQuery, session: AsyncSession, state: FSMContext) -> None:
        await state.clear()
        user_id = callback.from_user.id
        chat_id = callback.message.chat.id

        user, linked_nick = await _get_user_and_nick(user_id, session)

        # Check active session in DB or Redis
        sess_stmt = select(MinecraftSession).where(
            MinecraftSession.user_id == user_id,
            MinecraftSession.is_active == True,
        )
        active_session_row = (await session.execute(sess_stmt)).first()
        redis_session = None
        if core.redis:
            try:
                redis_session = await core.redis.get(f"mc:user_session:{user_id}")
            except Exception as e:
                logger.debug(f"Redis get session error: {e}")

        has_active_session = bool(active_session_row or redis_session)

        is_staff = user.is_staff if user else False
        is_disc_admin = user.is_discipline_admin if user else False
        is_head_admin = user.has_role("head_admin") if user else False

        from common.models.discipline import Discipline
        disc_stmt = select(Discipline).where(Discipline.slug == "minecraft")
        mc_disc = (await session.execute(disc_stmt)).scalar_one_or_none()
        is_mc_curator = bool(mc_disc and mc_disc.admin_id == user_id)

        can_manage_whitelist = is_staff and (is_head_admin or is_mc_curator or is_disc_admin)

        screen = get_minecraft_profile_screen(
            nickname=linked_nick,
            username=user.username if user else callback.from_user.username,
            telegram_id=user_id,
            has_active_session=has_active_session,
            can_manage_whitelist=can_manage_whitelist,
            full_name=user.full_name if user else None,
            phone_number=user.phone_number if user else None,
        )
        await core.navigator.render(
            user_id=user_id,
            chat_id=chat_id,
            screen=screen,
            screen_id="minecraft:profile",
            push_to_history=True,
        )
        await callback.answer()

    @router.callback_query(F.data.in_(["mc:change_nick", "mc:whitelist", "mc:whitelist_admin"]))
    async def cb_mc_change_nick_prompt(callback: CallbackQuery, state: FSMContext, session: AsyncSession) -> None:
        user_id = callback.from_user.id
        chat_id = callback.message.chat.id

        user_stmt = select(User).where(User.telegram_id == user_id)
        user = (await session.execute(user_stmt)).scalar_one_or_none()
        if not user:
            await callback.answer("⚠️ Сначала запустите бота через /start.", show_alert=True)
            return
        if user.is_banned:
            await callback.answer("⛔ Ваш доступ к Minecraft заблокирован.", show_alert=True)
            return

        await state.set_state(MinecraftProfileSG.waiting_for_nickname)
        screen = get_nickname_prompt_screen()
        await core.navigator.render(
            user_id=user_id,
            chat_id=chat_id,
            screen=screen,
            screen_id="minecraft:prompt_nick",
            push_to_history=True,
        )
        await callback.answer()

    @router.message(MinecraftProfileSG.waiting_for_nickname)
    async def process_nickname_change(message: Message, state: FSMContext, session: AsyncSession) -> None:
        user_id = message.from_user.id
        chat_id = message.chat.id
        nickname = (message.text or "").strip()

        if not re.fullmatch(r"^[A-Za-z0-9_]{3,16}$", nickname):
            screen = get_nickname_prompt_screen()
            error_screen = screen.__class__(
                text=(
                    "❌ <b>Недопустимый никнейм Minecraft!</b>\n\n"
                    "Никнейм должен содержать от 3 до 16 символов (только латиница, цифры и _).\n"
                    "Пример: <code>Alex_2024</code>\n\n"
                    "Попробуйте еще раз:"
                ),
                reply_markup=screen.reply_markup,
            )
            await core.navigator.render(
                user_id=user_id,
                chat_id=chat_id,
                screen=error_screen,
                push_to_history=False,
            )
            return

        from fastapi import HTTPException
        from services.minecraft_access_service import set_mc_nickname

        try:
            await set_mc_nickname(
                session=session,
                redis=core.redis,
                telegram_id=user_id,
                new_nickname=nickname,
            )
        except HTTPException as exc:
            screen = get_nickname_prompt_screen()
            error_screen = screen.__class__(
                text=f"❌ <b>{exc.detail}</b>\n\nПопробуйте другой никнейм:",
                reply_markup=screen.reply_markup,
            )
            await core.navigator.render(
                user_id=user_id,
                chat_id=chat_id,
                screen=error_screen,
                push_to_history=False,
            )
            return

        await state.clear()

        screen = get_whitelist_success_screen(
            nickname=nickname,
            status_message="Отображаемый никнейм обновлён",
        )
        await core.navigator.render(
            user_id=user_id,
            chat_id=chat_id,
            screen=screen,
            screen_id="minecraft:whitelist_success",
            push_to_history=True,
        )

    # --------------------------------------------------------------------------
    # 4. Submodule C: 👥 Друзья (cb_mc_friends)
    # --------------------------------------------------------------------------
    friends_router = Router(name="minecraft_friends_router")

    @friends_router.callback_query(F.data.in_(["cb_mc_friends", "mc:friends"]))
    async def cb_mc_friends(callback: CallbackQuery, session: AsyncSession, state: FSMContext) -> None:
        await state.clear()
        user_id = callback.from_user.id
        chat_id = callback.message.chat.id

        # Total friends count
        f_count_stmt = select(func.count(MinecraftFriendship.id)).where(MinecraftFriendship.user_id == user_id)
        total_friends = (await session.execute(f_count_stmt)).scalar() or 0

        # Pending requests count
        req_count_stmt = select(func.count(MinecraftFriendRequest.id)).where(
            MinecraftFriendRequest.receiver_id == user_id,
            MinecraftFriendRequest.status == "pending",
        )
        pending_count = (await session.execute(req_count_stmt)).scalar() or 0

        # Check online friends via Redis or mock count
        online_friends = 0
        if total_friends > 0:
            # Query friends to check active sessions
            f_stmt = select(MinecraftFriendship).where(MinecraftFriendship.user_id == user_id)
            friendships = (await session.execute(f_stmt)).scalars().all()
            for f in friendships:
                if core.redis:
                    try:
                        if await core.redis.exists(f"mc:user_session:{f.friend_id}"):
                            online_friends += 1
                    except Exception:
                        pass

        screen = get_minecraft_friends_hub_screen(
            total_friends=total_friends,
            online_friends=online_friends,
            pending_requests_count=pending_count,
        )
        await core.navigator.render(
            user_id=user_id,
            chat_id=chat_id,
            screen=screen,
            screen_id="minecraft:friends",
            push_to_history=True,
        )
        await callback.answer()

    @friends_router.callback_query(F.data.startswith("mc:friends_list"))
    async def cb_mc_friends_list(callback: CallbackQuery, session: AsyncSession) -> None:
        user_id = callback.from_user.id
        chat_id = callback.message.chat.id

        parts = callback.data.split(":")
        page = int(parts[2]) if len(parts) > 2 and parts[2].isdigit() else 1

        f_stmt = select(MinecraftFriendship).where(MinecraftFriendship.user_id == user_id)
        friendships = (await session.execute(f_stmt)).scalars().all()

        friends_data: list[dict] = []
        for f in friendships:
            f_user_stmt = select(User).where(User.telegram_id == f.friend_id)
            f_user = (await session.execute(f_user_stmt)).scalar_one_or_none()

            wl_stmt = select(MinecraftWhitelist).where(MinecraftWhitelist.user_id == f.friend_id)
            wl = (await session.execute(wl_stmt)).scalar_one_or_none()

            nick = wl.nickname if (wl and wl.is_active) else (
                f_user.minecraft_nickname if f_user and f_user.minecraft_nickname else (
                    f_user.username if f_user and f_user.username else f"User_{f.friend_id}"
                )
            )
            tag = f"@{f_user.username}" if f_user and f_user.username else f"ID: {f.friend_id}"

            is_online = False
            if core.redis:
                try:
                    is_online = bool(await core.redis.exists(f"mc:user_session:{f.friend_id}"))
                except Exception:
                    pass

            friends_data.append({
                "nickname": nick,
                "telegram_tag": tag,
                "is_online": is_online,
            })

        screen = get_minecraft_friends_list_screen(friends=friends_data, page=page, page_size=5)
        await core.navigator.render(
            user_id=user_id,
            chat_id=chat_id,
            screen=screen,
            screen_id="minecraft:friends_list",
            push_to_history=True,
        )
        await callback.answer()

    @friends_router.callback_query(F.data == "mc:add_friend")
    async def cb_mc_add_friend_prompt(callback: CallbackQuery, state: FSMContext) -> None:
        await state.set_state(MinecraftProfileSG.waiting_for_friend_tag)
        user_id = callback.from_user.id
        chat_id = callback.message.chat.id

        screen = get_minecraft_add_friend_prompt_screen()
        await core.navigator.render(
            user_id=user_id,
            chat_id=chat_id,
            screen=screen,
            screen_id="minecraft:prompt_add_friend",
            push_to_history=True,
        )
        await callback.answer()

    @friends_router.message(MinecraftProfileSG.waiting_for_friend_tag)
    async def process_add_friend(message: Message, state: FSMContext, session: AsyncSession) -> None:
        user_id = message.from_user.id
        chat_id = message.chat.id
        query = (message.text or "").strip()
        clean_query = query.lstrip("@").lower()

        if not clean_query:
            await message.answer("⚠️ Пожалуйста, введите корректный @username или Minecraft никнейм:")
            return

        # 1. Search in users table
        target_stmt = select(User).where(
            or_(
                func.lower(User.username) == clean_query,
                func.lower(User.barcode) == clean_query,
                func.lower(User.email) == clean_query,
                func.lower(User.minecraft_nickname) == clean_query,
            )
        )
        target_user = (await session.execute(target_stmt)).scalar_one_or_none()

        # 2. Search in minecraft_whitelist
        if not target_user:
            wl_stmt = select(MinecraftWhitelist).where(func.lower(MinecraftWhitelist.nickname) == clean_query)
            wl_entry = (await session.execute(wl_stmt)).scalar_one_or_none()
            if wl_entry:
                u_stmt = select(User).where(User.telegram_id == wl_entry.user_id)
                target_user = (await session.execute(u_stmt)).scalar_one_or_none()

        if not target_user:
            await message.answer(
                f"❌ Пользователь «{query}» не найден в системе AITU Gaming Hub.\n"
                "Убедитесь, что друг запустил бота и привязал аккаунт, либо попробуйте снова:"
            )
            return

        if target_user.telegram_id == user_id:
            await message.answer("⚠️ Вы не можете отправить заявку в друзья самому себе!")
            return

        # Check existing friendship
        existing_friend_stmt = select(MinecraftFriendship).where(
            MinecraftFriendship.user_id == user_id,
            MinecraftFriendship.friend_id == target_user.telegram_id,
        )
        existing_friend = (await session.execute(existing_friend_stmt)).scalar_one_or_none()
        if existing_friend:
            await state.clear()
            await message.answer("ℹ️ Вы уже являетесь друзьями с этим игроком!")
            return

        # Check existing pending request
        existing_req_stmt = select(MinecraftFriendRequest).where(
            MinecraftFriendRequest.sender_id == user_id,
            MinecraftFriendRequest.receiver_id == target_user.telegram_id,
            MinecraftFriendRequest.status == "pending",
        )
        existing_req = (await session.execute(existing_req_stmt)).scalar_one_or_none()
        if existing_req:
            await state.clear()
            await message.answer("ℹ️ Заявка в друзья этому игроку уже была отправлена ранее и ожидает подтверждения.")
            return

        # Add new request
        new_req = MinecraftFriendRequest(
            sender_id=user_id,
            receiver_id=target_user.telegram_id,
            status="pending",
        )
        session.add(new_req)
        await session.commit()
        await state.clear()

        # Notify recipient via bot if possible
        try:
            sender_tag = f"@{message.from_user.username}" if message.from_user.username else message.from_user.full_name
            await core.bot.send_message(
                chat_id=target_user.telegram_id,
                text=f"📬 <b>Новая заявка в друзья Minecraft!</b>\n\nИгрок {sender_tag} хочет добавить вас в друзья на сервере AITU SMP.\nОткройте <code>/minecraft</code> → 👥 Друзья → 📥 Заявки, чтобы принять.",
                parse_mode="HTML",
            )
        except Exception as exc:
            logger.debug(f"Could not notify friend request recipient {target_user.telegram_id}: {exc}")

        target_name = f"@{target_user.username}" if target_user.username else target_user.first_name
        await message.answer(f"🎉 Заявка в друзья успешно отправлена игроку <b>{target_name}</b>!")

        # Rerender friends hub
        f_count_stmt = select(func.count(MinecraftFriendship.id)).where(MinecraftFriendship.user_id == user_id)
        total_friends = (await session.execute(f_count_stmt)).scalar() or 0
        req_count_stmt = select(func.count(MinecraftFriendRequest.id)).where(
            MinecraftFriendRequest.receiver_id == user_id,
            MinecraftFriendRequest.status == "pending",
        )
        pending_count = (await session.execute(req_count_stmt)).scalar() or 0

        screen = get_minecraft_friends_hub_screen(
            total_friends=total_friends,
            online_friends=0,
            pending_requests_count=pending_count,
        )
        await core.navigator.render(
            user_id=user_id,
            chat_id=chat_id,
            screen=screen,
            screen_id="minecraft:friends",
            push_to_history=False,
        )

    @friends_router.callback_query(F.data == "mc:friend_requests")
    async def cb_mc_friend_requests(callback: CallbackQuery, session: AsyncSession) -> None:
        user_id = callback.from_user.id
        chat_id = callback.message.chat.id

        req_stmt = select(MinecraftFriendRequest).where(
            MinecraftFriendRequest.receiver_id == user_id,
            MinecraftFriendRequest.status == "pending",
        )
        requests = (await session.execute(req_stmt)).scalars().all()

        requests_data: list[dict] = []
        for r in requests:
            s_user_stmt = select(User).where(User.telegram_id == r.sender_id)
            s_user = (await session.execute(s_user_stmt)).scalar_one_or_none()

            wl_stmt = select(MinecraftWhitelist).where(MinecraftWhitelist.user_id == r.sender_id)
            wl = (await session.execute(wl_stmt)).scalar_one_or_none()

            nick = wl.nickname if (wl and wl.is_active) else (
                s_user.minecraft_nickname if s_user and s_user.minecraft_nickname else (
                    s_user.username if s_user and s_user.username else f"User_{r.sender_id}"
                )
            )
            tag = f"@{s_user.username}" if s_user and s_user.username else f"ID: {r.sender_id}"

            requests_data.append({
                "id": r.id,
                "from_nickname": nick,
                "from_tag": tag,
            })

        screen = get_minecraft_friend_requests_screen(requests=requests_data)
        await core.navigator.render(
            user_id=user_id,
            chat_id=chat_id,
            screen=screen,
            screen_id="minecraft:requests",
            push_to_history=True,
        )
        await callback.answer()

    @friends_router.callback_query(F.data.startswith("mc:accept_req:"))
    async def cb_mc_accept_request(callback: CallbackQuery, session: AsyncSession) -> None:
        req_id_str = callback.data.split(":")[2]
        if not req_id_str.isdigit():
            await callback.answer("Ошибка запроса.", show_alert=True)
            return

        req_id = int(req_id_str)
        user_id = callback.from_user.id

        stmt = select(MinecraftFriendRequest).where(
            MinecraftFriendRequest.id == req_id,
            MinecraftFriendRequest.receiver_id == user_id,
            MinecraftFriendRequest.status == "pending",
        )
        req = (await session.execute(stmt)).scalar_one_or_none()
        if not req:
            await callback.answer("Заявка уже обработана или не найдена.", show_alert=True)
            return

        req.status = "accepted"

        # Bidirectional friendship
        f1_stmt = select(MinecraftFriendship).where(
            MinecraftFriendship.user_id == user_id,
            MinecraftFriendship.friend_id == req.sender_id,
        )
        if not (await session.execute(f1_stmt)).scalar_one_or_none():
            session.add(MinecraftFriendship(user_id=user_id, friend_id=req.sender_id))

        f2_stmt = select(MinecraftFriendship).where(
            MinecraftFriendship.user_id == req.sender_id,
            MinecraftFriendship.friend_id == user_id,
        )
        if not (await session.execute(f2_stmt)).scalar_one_or_none():
            session.add(MinecraftFriendship(user_id=req.sender_id, friend_id=user_id))

        await session.commit()
        await callback.answer("✅ Заявка в друзья принята!", show_alert=True)

        # Refresh requests view
        await cb_mc_friend_requests(callback=callback, session=session)

    @friends_router.callback_query(F.data.startswith("mc:decline_req:"))
    async def cb_mc_decline_request(callback: CallbackQuery, session: AsyncSession) -> None:
        req_id_str = callback.data.split(":")[2]
        if not req_id_str.isdigit():
            await callback.answer("Ошибка запроса.", show_alert=True)
            return

        req_id = int(req_id_str)
        user_id = callback.from_user.id

        stmt = select(MinecraftFriendRequest).where(
            MinecraftFriendRequest.id == req_id,
            MinecraftFriendRequest.receiver_id == user_id,
            MinecraftFriendRequest.status == "pending",
        )
        req = (await session.execute(stmt)).scalar_one_or_none()
        if not req:
            await callback.answer("Заявка уже обработана или не найдена.", show_alert=True)
            return

        req.status = "declined"
        await session.commit()
        await callback.answer("❌ Заявка отклонена.", show_alert=True)

        # Refresh requests view
        await cb_mc_friend_requests(callback=callback, session=session)

    if ENABLE_MINECRAFT_FRIENDS:
        router.include_router(friends_router)

    # --------------------------------------------------------------------------
    # 5. Submodule D: 📢 Канал дисциплины (cb_mc_channel)
    # --------------------------------------------------------------------------
    @router.callback_query(F.data.in_(["cb_mc_channel", "mc:channel"]))
    async def cb_mc_channel(callback: CallbackQuery) -> None:
        user_id = callback.from_user.id
        chat_id = callback.message.chat.id

        screen = get_minecraft_channel_screen(
            channel_url=settings.MINECRAFT_CHANNEL_URL,
            chat_url=settings.MINECRAFT_CHAT_URL,
        )
        await core.navigator.render(
            user_id=user_id,
            chat_id=chat_id,
            screen=screen,
            screen_id="minecraft:channel",
            push_to_history=True,
        )
        await callback.answer()

    # --------------------------------------------------------------------------
    # 6. Legacy & Informational Callbacks
    # --------------------------------------------------------------------------
    @router.callback_query(F.data == "mc:rules")
    async def cb_minecraft_rules(callback: CallbackQuery) -> None:
        user_id = callback.from_user.id
        chat_id = callback.message.chat.id
        screen = get_rules_screen()
        await core.navigator.render(
            user_id=user_id,
            chat_id=chat_id,
            screen=screen,
            screen_id="minecraft:rules",
            push_to_history=True,
        )
        await callback.answer()

    @router.callback_query(F.data == "mc:noop")
    async def cb_minecraft_noop(callback: CallbackQuery) -> None:
        await callback.answer()

    # --------------------------------------------------------------------------
    # 7. Admin Minecraft Access Commands (/mc_wl, /mc_ban, /mc_unban, /mc_info)
    # --------------------------------------------------------------------------
    async def _require_admin(message: Message, session: AsyncSession) -> User | None:
        actor = (
            await session.execute(select(User).where(User.telegram_id == message.from_user.id))
        ).scalar_one_or_none()
        if not actor or not actor.is_admin:
            await message.answer("⛔ Недостаточно прав. Команда доступна только администраторам.")
            return None
        return actor

    def _parse_duration_minutes(token: str) -> int | None:
        m = re.match(r"^(\d+)([mhd])$", token.strip().lower())
        if not m:
            return None
        val, unit = int(m.group(1)), m.group(2)
        if unit == "m":
            return val
        if unit == "h":
            return val * 60
        return val * 1440

    @router.message(Command("mc_wl"))
    async def cmd_mc_whitelist(message: Message, session: AsyncSession) -> None:
        if not await _require_admin(message, session):
            return
        parts = (message.text or "").split(maxsplit=2)
        if len(parts) < 3 or parts[1].lower() not in ("add", "remove"):
            await message.answer("Использование: <code>/mc_wl add|remove &lt;telegram_id|@username&gt;</code>", parse_mode="HTML")
            return

        from services.minecraft_access_service import resolve_user, set_whitelist_status

        target = await resolve_user(session, parts[2])
        if not target:
            await message.answer("❌ Игрок не найден в базе данных.")
            return

        enabled = parts[1].lower() == "add"
        user, rcon_msg = await set_whitelist_status(session, target.telegram_id, enabled)
        status_txt = "добавлен в вайтлист ✅" if enabled else "удалён из вайтлиста ❌"
        extra = f"\nRCON: <code>{rcon_msg}</code>" if rcon_msg else ""
        await message.answer(
            f"Игрок <code>{user.telegram_id}</code> (@{user.username or '—'}) {status_txt}.{extra}",
            parse_mode="HTML",
        )

    @router.message(Command("mc_ban"))
    async def cmd_mc_ban(message: Message, session: AsyncSession) -> None:
        if not await _require_admin(message, session):
            return
        parts = (message.text or "").split()
        if len(parts) < 2:
            await message.answer("Использование: <code>/mc_ban &lt;telegram_id|@username&gt; [30m|2h|7d] [причина]</code>", parse_mode="HTML")
            return

        from services.minecraft_access_service import ban_player, resolve_user

        target = await resolve_user(session, parts[1])
        if not target:
            await message.answer("❌ Игрок не найден в базе данных.")
            return

        duration_min = None
        reason_parts = parts[2:]
        if reason_parts:
            parsed_dur = _parse_duration_minutes(reason_parts[0])
            if parsed_dur is not None:
                duration_min = parsed_dur
                reason_parts = reason_parts[1:]
        reason = " ".join(reason_parts).strip() or "Нарушение правил сервера"

        user, rcon_msg = await ban_player(
            session=session,
            redis=core.redis,
            telegram_id=target.telegram_id,
            reason=reason,
            duration_minutes=duration_min,
        )
        until_txt = user.banned_until.strftime("%d.%m.%Y %H:%M UTC") if user.banned_until else "навсегда"
        extra = f"\nRCON: <code>{rcon_msg}</code>" if rcon_msg else ""
        await message.answer(
            f"🔨 Игрок <code>{user.telegram_id}</code> (@{user.username or '—'}) забанен ({until_txt}).\nПричина: {user.ban_reason}{extra}",
            parse_mode="HTML",
        )

    @router.message(Command("mc_unban"))
    async def cmd_mc_unban(message: Message, session: AsyncSession) -> None:
        if not await _require_admin(message, session):
            return
        parts = (message.text or "").split(maxsplit=1)
        if len(parts) < 2:
            await message.answer("Использование: <code>/mc_unban &lt;telegram_id|@username&gt;</code>", parse_mode="HTML")
            return

        from services.minecraft_access_service import resolve_user, unban_player

        target = await resolve_user(session, parts[1])
        if not target:
            await message.answer("❌ Игрок не найден в базе данных.")
            return

        user, sync_msg = await unban_player(session, target.telegram_id)
        extra = f"\nMod API: <code>{sync_msg}</code>" if sync_msg else ""
        await message.answer(
            f"✅ Бан снят с игрока <code>{user.telegram_id}</code> (@{user.username or '—'}).{extra}",
            parse_mode="HTML",
        )

    @router.message(Command("mc_info"))
    async def cmd_mc_info(message: Message, session: AsyncSession) -> None:
        if not await _require_admin(message, session):
            return
        parts = (message.text or "").split(maxsplit=1)
        if len(parts) < 2:
            await message.answer("Использование: <code>/mc_info &lt;telegram_id|@username&gt;</code>", parse_mode="HTML")
            return

        from services.minecraft_access_service import generate_mc_uuid, get_live_server_state, is_ban_active, resolve_user

        target = await resolve_user(session, parts[1])
        if not target:
            await message.answer("❌ Игрок не найден в базе данных.")
            return

        wl = (
            await session.execute(select(MinecraftWhitelist).where(MinecraftWhitelist.user_id == target.telegram_id))
        ).scalar_one_or_none()
        banned = await is_ban_active(target, session)
        whitelisted = bool(target.is_whitelisted or (wl and wl.is_active))
        mc_uuid = generate_mc_uuid(target.telegram_id)

        async def _redis_get(key: str):
            return await core.redis.get(key) if core.redis else None

        server_online, primary_live, online_tg_ids, online_uuids = await get_live_server_state(session, _redis_get)
        is_online = target.telegram_id in online_tg_ids or mc_uuid.lower() in online_uuids
        srv_tps = primary_live.get("tps") if primary_live else None
        srv_line = f"🟢 Онлайн (TPS: {srv_tps})" if server_online else "⚪ Оффлайн"
        ban_line = (
            f"🚫 Забанен ({target.banned_until.strftime('%d.%m.%Y %H:%M UTC') if target.banned_until else 'навсегда'}) — {target.ban_reason}"
            if banned
            else "✅ Нет"
        )
        await message.answer(
            f"<b>Карточка игрока</b>\n"
            f"• Telegram ID: <code>{target.telegram_id}</code>\n"
            f"• Username: @{target.username or '—'}\n"
            f"• MC Ник: <code>{target.minecraft_nickname or (wl.nickname if wl else '—')}</code>\n"
            f"• UUID: <code>{mc_uuid}</code>\n"
            f"• Статус в игре: {'🟢 В игре' if is_online else '⚪ Оффлайн'}\n"
            f"• Сервер: {srv_line}\n"
            f"• Вайтлист: {'✅ Да' if whitelisted else '❌ Нет'}\n"
            f"• Бан: {ban_line}",
            parse_mode="HTML",
        )

    @router.callback_query(F.data == "mc:apply_servers")
    async def cb_mc_apply_servers(callback: CallbackQuery, session: AsyncSession, state: FSMContext) -> None:
        await state.clear()
        from common.models.minecraft import MinecraftServerAccess
        from plugins.minecraft.screens import get_minecraft_servers_apply_screen

        user_id = callback.from_user.id
        rows = (
            await session.execute(
                select(MinecraftServerAccess).where(MinecraftServerAccess.user_id == user_id)
            )
        ).scalars().all()
        access_map = {r.server_slug: r.status for r in rows}
        screen = get_minecraft_servers_apply_screen(access_map)
        await core.navigator.render(
            user_id=user_id,
            chat_id=callback.message.chat.id,
            screen=screen,
            screen_id="minecraft:apply_servers",
            push_to_history=True,
        )
        await callback.answer()

    @router.callback_query(F.data.startswith("mc:apply:"))
    async def cb_mc_apply_choose_server(callback: CallbackQuery, session: AsyncSession, state: FSMContext) -> None:
        server_slug = callback.data.split(":", 2)[2]
        if server_slug not in settings.NORTHGRID_SERVERS:
            await callback.answer("Неизвестный сервер.", show_alert=True)
            return

        from common.models.minecraft import MinecraftServerAccess
        from plugins.minecraft.screens import get_minecraft_platform_screen

        user_id = callback.from_user.id
        user = (await session.execute(select(User).where(User.telegram_id == user_id))).scalar_one_or_none()
        if not user:
            await callback.answer("Сначала запустите бота через /start.", show_alert=True)
            return
        if user.is_banned:
            await callback.answer("⛔ Ваш доступ к Minecraft заблокирован.", show_alert=True)
            return

        existing = (
            await session.execute(
                select(MinecraftServerAccess).where(
                    MinecraftServerAccess.user_id == user_id,
                    MinecraftServerAccess.server_slug == server_slug,
                )
            )
        ).scalar_one_or_none()
        if existing and existing.status in {"approved", "pending", "banned"}:
            await callback.answer(f"Текущий статус заявки: {existing.status}", show_alert=True)
            return

        await state.update_data(server_slug=server_slug)
        await state.set_state(MinecraftProfileSG.waiting_for_server_platform)
        screen = get_minecraft_platform_screen(server_slug)
        await core.navigator.render(
            user_id=user_id,
            chat_id=callback.message.chat.id,
            screen=screen,
            screen_id="minecraft:apply_platform",
            push_to_history=True,
        )
        await callback.answer()

    @router.callback_query(MinecraftProfileSG.waiting_for_server_platform, F.data.startswith("mc:plat:"))
    async def cb_mc_apply_platform(callback: CallbackQuery, state: FSMContext) -> None:
        platform = callback.data.split(":", 2)[2]
        if platform not in {"java", "bedrock"}:
            await callback.answer("Некорректная платформа.", show_alert=True)
            return

        from plugins.minecraft.screens import get_minecraft_server_nick_prompt

        data = await state.get_data()
        server_slug = data.get("server_slug", "northgrid-vanilla")
        await state.update_data(platform=platform)
        await state.set_state(MinecraftProfileSG.waiting_for_server_nick)
        screen = get_minecraft_server_nick_prompt(server_slug, platform)
        await core.navigator.render(
            user_id=callback.from_user.id,
            chat_id=callback.message.chat.id,
            screen=screen,
            screen_id="minecraft:apply_nick",
            push_to_history=True,
        )
        await callback.answer()

    @router.message(MinecraftProfileSG.waiting_for_server_nick)
    async def process_mc_server_nick(message: Message, state: FSMContext, session: AsyncSession) -> None:
        from common.models.minecraft import MinecraftServerAccess, format_mc_nickname_for_platform
        from plugins.minecraft.screens import get_minecraft_server_nick_prompt, get_minecraft_servers_apply_screen

        data = await state.get_data()
        server_slug = data.get("server_slug", "northgrid-vanilla")
        platform = data.get("platform", "java")
        raw_nick = (message.text or "").strip().lstrip(".")

        if not re.fullmatch(r"^[A-Za-z0-9_]{3,16}$", raw_nick):
            screen = get_minecraft_server_nick_prompt(server_slug, platform)
            err = screen.__class__(
                text="❌ <b>Неверный формат никнейма!</b>\nИспользуйте 3–16 символов (латиница, цифры, _):",
                reply_markup=screen.reply_markup,
            )
            await core.navigator.render(user_id=message.from_user.id, chat_id=message.chat.id, screen=err, push_to_history=False)
            return

        formatted_nick = format_mc_nickname_for_platform(raw_nick, platform)
        user_id = message.from_user.id
        user = (await session.execute(select(User).where(User.telegram_id == user_id))).scalar_one_or_none()
        if not user:
            await state.clear()
            await message.answer("⚠️ Сначала запустите бота через /start.")
            return

        access = (
            await session.execute(
                select(MinecraftServerAccess).where(
                    MinecraftServerAccess.user_id == user_id,
                    MinecraftServerAccess.server_slug == server_slug,
                )
            )
        ).scalar_one_or_none()
        if access:
            access.platform = platform
            access.mc_nickname = formatted_nick
            access.status = "pending"
        else:
            access = MinecraftServerAccess(
                user_id=user_id,
                server_slug=server_slug,
                platform=platform,
                mc_nickname=formatted_nick,
                status="pending",
            )
            session.add(access)

        if not user.minecraft_nickname:
            user.minecraft_nickname = formatted_nick

        await session.commit()
        await session.refresh(access)
        await state.clear()

        admin_chat_id = settings.ADMIN_CHAT_ID or settings.HELPDESK_ADMIN_CHAT_ID or settings.STAFF_MAIN_CHAT_ID
        if admin_chat_id and core.bot:
            srv = settings.NORTHGRID_SERVERS.get(server_slug, {"name": server_slug})
            admin_kb = InlineKeyboardMarkup(
                inline_keyboard=[
                    [
                        InlineKeyboardButton(text="✅ Одобрить", callback_data=f"mc_wl:approve:{access.id}"),
                        InlineKeyboardButton(text="❌ Отклонить", callback_data=f"mc_wl:reject:{access.id}"),
                    ]
                ]
            )
            try:
                await core.bot.send_message(
                    chat_id=admin_chat_id,
                    text=(
                        f"📥 <b>Заявка на сервер {srv['name']}</b>\n\n"
                        f"• ФИО: <b>{user.full_name or '—'}</b>\n"
                        f"• Группа: <b>{user.academic_group or '—'}</b>\n"
                        f"• Телефон: <code>{user.phone_number or '—'}</code>\n"
                        f"• Платформа: <b>{platform.upper()}</b>\n"
                        f"• Никнейм: <code>{formatted_nick}</code>\n"
                        f"• Telegram: @{user.username or '—'} (<code>{user_id}</code>)"
                    ),
                    parse_mode="HTML",
                    reply_markup=admin_kb,
                )
            except Exception as exc:
                logger.warning(f"Failed to send MC server application to admin chat: {exc}")

        rows = (
            await session.execute(select(MinecraftServerAccess).where(MinecraftServerAccess.user_id == user_id))
        ).scalars().all()
        screen = get_minecraft_servers_apply_screen({r.server_slug: r.status for r in rows})
        await core.navigator.render(
            user_id=user_id,
            chat_id=message.chat.id,
            screen=screen,
            screen_id="minecraft:apply_servers",
            push_to_history=True,
        )

    @router.callback_query(F.data.startswith("mc_wl:"))
    async def cb_mc_server_wl_decision(callback: CallbackQuery, session: AsyncSession) -> None:
        _, action, target_id_str = callback.data.split(":", 2)
        if not target_id_str.isdigit() or action not in {"approve", "reject", "approve_user", "reject_user"}:
            await callback.answer("Некорректный запрос.", show_alert=True)
            return

        from common.models.minecraft import MinecraftServerAccess

        new_status = "approved" if action.startswith("approve") else "rejected"
        target_id = int(target_id_str)

        if action.endswith("_user"):
            rows = (
                await session.execute(
                    select(MinecraftServerAccess).where(MinecraftServerAccess.user_id == target_id)
                )
            ).scalars().all()
            if not rows:
                await callback.answer("Заявка не найдена.", show_alert=True)
                return
            for r in rows:
                r.status = new_status
                r.reviewed_by = callback.from_user.id
            user = (await session.execute(select(User).where(User.telegram_id == target_id))).scalar_one_or_none()
            if user and new_status == "approved":
                user.is_whitelisted = True
            await session.commit()
            notify_user_id = target_id
            notify_text = (
                "🎉 <b>Ваша заявка в вайтлист NorthGrid одобрена!</b>"
                if new_status == "approved"
                else "❌ Ваша заявка в вайтлист NorthGrid отклонена администратором."
            )
        else:
            access = (
                await session.execute(select(MinecraftServerAccess).where(MinecraftServerAccess.id == target_id))
            ).scalar_one_or_none()
            if not access:
                await callback.answer("Заявка не найдена.", show_alert=True)
                return
            access.status = new_status
            access.reviewed_by = callback.from_user.id
            await session.commit()
            notify_user_id = access.user_id
            srv = settings.NORTHGRID_SERVERS.get(access.server_slug, {"name": access.server_slug, "address": "mc.y-not-devs.com", "java_port": "25565", "bedrock_port": "19132"})
            if new_status == "approved":
                port = srv["bedrock_port"] if access.platform == "bedrock" else srv["java_port"]
                notify_text = (
                    f"🎉 <b>Заявка одобрена!</b>\n\n"
                    f"Сервер: <b>{srv['name']}</b>\n"
                    f"Никнейм: <code>{access.mc_nickname}</code>\n"
                    f"Адрес: <code>{srv['address']}</code>\n"
                    f"Порт: <code>{port}</code>"
                )
            else:
                notify_text = f"❌ Ваша заявка на сервер <b>{srv['name']}</b> отклонена администратором."

        if callback.message:
            badge = "✅ Одобрено" if new_status == "approved" else "❌ Отклонено"
            await callback.message.edit_text(
                f"{callback.message.html_text}\n\n<b>Решение:</b> {badge} (@{callback.from_user.username or callback.from_user.id})",
                parse_mode="HTML",
                reply_markup=None,
            )

        if core.bot:
            menu_kb = InlineKeyboardMarkup(
                inline_keyboard=[[InlineKeyboardButton(text="🎮 Меню Minecraft", callback_data="nav:minecraft")]]
            )
            sent = False
            try:
                anchor_id = await core.navigator.get_anchor_id(notify_user_id)
                if anchor_id:
                    await core.bot.edit_message_text(
                        chat_id=notify_user_id,
                        message_id=anchor_id,
                        text=notify_text,
                        parse_mode="HTML",
                        reply_markup=menu_kb,
                    )
                    sent = True
            except Exception:
                sent = False
            if not sent:
                try:
                    await core.bot.send_message(
                        chat_id=notify_user_id,
                        text=notify_text,
                        parse_mode="HTML",
                        reply_markup=menu_kb,
                    )
                except Exception as exc:
                    logger.warning(f"Failed to notify player {notify_user_id}: {exc}")

        await callback.answer(f"Статус: {new_status}")

    @router.callback_query(F.data.startswith("mc_2fa:"))
    async def cb_mc_2fa_decision(callback: CallbackQuery) -> None:
        _, action, server_slug, nick_lower = callback.data.split(":", 3)
        pending_key = f"mc:pending_2fa:{server_slug}:{nick_lower}"
        session_key = f"mc:session:{server_slug}:{nick_lower}"

        if not core.redis:
            await callback.answer("Redis недоступен.", show_alert=True)
            return

        menu_kb = InlineKeyboardMarkup(
            inline_keyboard=[[InlineKeyboardButton(text="🎮 Меню Minecraft", callback_data="nav:minecraft")]]
        )

        if action == "allow":
            pending_ip = await core.redis.get(pending_key)
            if not pending_ip:
                await callback.answer("⌛ Запрос 2FA истёк.", show_alert=True)
                return
            await core.redis.set(session_key, pending_ip, ex=6 * 3600)
            await core.redis.delete(pending_key)
            text_out = f"✅ Вход для <code>{nick_lower}</code> с IP <code>{pending_ip}</code> разрешён на 6 часов."
            if callback.message:
                await callback.message.edit_text(text_out, parse_mode="HTML", reply_markup=menu_kb)
            if core.bot:
                try:
                    anchor_id = await core.navigator.get_anchor_id(callback.from_user.id)
                    if anchor_id and (not callback.message or anchor_id != callback.message.message_id):
                        await core.bot.edit_message_text(
                            chat_id=callback.from_user.id,
                            message_id=anchor_id,
                            text=text_out,
                            parse_mode="HTML",
                            reply_markup=menu_kb,
                        )
                except Exception:
                    pass
            await callback.answer("Вход разрешён!")
        elif action == "deny":
            await core.redis.delete(pending_key, session_key)
            text_out = f"🚫 Вход для <code>{nick_lower}</code> отклонён."
            if callback.message:
                await callback.message.edit_text(text_out, parse_mode="HTML", reply_markup=menu_kb)
            if core.bot:
                try:
                    anchor_id = await core.navigator.get_anchor_id(callback.from_user.id)
                    if anchor_id and (not callback.message or anchor_id != callback.message.message_id):
                        await core.bot.edit_message_text(
                            chat_id=callback.from_user.id,
                            message_id=anchor_id,
                            text=text_out,
                            parse_mode="HTML",
                            reply_markup=menu_kb,
                        )
                except Exception:
                    pass
            await callback.answer("Вход отклонён.")

    @router.message(Command("online"))
    async def cmd_mc_online(message: Message, session: AsyncSession) -> None:
        from common.models.minecraft import MinecraftServer
        from services.minecraft_access_service import get_live_server_state

        async def _redis_get(key: str):
            return await core.redis.get(key) if core.redis else None

        server_online, primary_live, online_tg_ids, _ = await get_live_server_state(session, _redis_get)
        servers = (await session.execute(select(MinecraftServer))).scalars().all()
        lines = ["🟢 <b>Онлайн серверов NorthGrid Minecraft</b>\n"]
        if servers:
            for s in servers:
                raw_live = await _redis_get(f"mc:server_live:{s.server_id}")
                live = json.loads(raw_live) if raw_live else {}
                players = live.get("players_online", 0)
                tps = live.get("tps")
                status_icon = "🟢" if raw_live else "⚪"
                tps_txt = f" · TPS: <code>{tps}</code>" if tps is not None else ""
                lines.append(f"• {status_icon} <b>{s.name}</b>: <code>{players}/{s.max_players}</code>{tps_txt}")
        else:
            players = primary_live.get("players_online", 0) if primary_live else len(online_tg_ids)
            status_icon = "🟢" if server_online else "⚪"
            lines.append(f"• {status_icon} <b>NorthGrid</b>: <code>{players}</code> игроков онлайн")

        await message.answer("\n".join(lines), parse_mode="HTML")

    return router
