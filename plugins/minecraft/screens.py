import math
from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup
from common.config import settings
from common.dtos.screen import Screen
from common.texts import get_text

ENABLE_MINECRAFT_FRIENDS = False
ENABLE_MINECRAFT_COPY_IP = False


def get_minecraft_home_screen(
    linked_nick: str | None = None,
    online: int = 14,
    max_players: int = 50,
    server_ip: str | None = None,
) -> Screen:
    """
    Minecraft Discipline Hub Dashboard screen.
    """
    addr = server_ip or settings.MINECRAFT_SERVER_IP
    if linked_nick:
        nick_info = get_text("minecraft.home.nick_linked", nickname=linked_nick)
    else:
        nick_info = get_text("minecraft.home.nick_unlinked")

    text = get_text(
        "minecraft.home.text",
        nick_info=nick_info,
        online=online,
        max_players=max_players,
        addr=addr,
    )

    buttons = [
        [
            InlineKeyboardButton(text="🌲 Vanilla+ (Paper 26.1)", callback_data="mc:srv:northgrid-vanilla"),
        ],
        [
            InlineKeyboardButton(text="⚙️ Modded (Ascension of Ages)", callback_data="mc:srv:northgrid-modded"),
        ],
        [
            InlineKeyboardButton(text="👤 Профиль", callback_data="cb_mc_profile"),
        ],
        [
            InlineKeyboardButton(text="⬅ Назад", callback_data="nav:disciplines"),
        ],
    ]

    return Screen(text=text, reply_markup=InlineKeyboardMarkup(inline_keyboard=buttons))


def get_minecraft_servers_screen(
    server_name: str,
    version: str,
    online: int,
    max_players: int,
    address: str,
    motd: str,
    modpack_url: str,
) -> Screen:
    """Submodule A: 🌐 Сервера screen."""
    text = get_text(
        "minecraft.servers.text",
        server_name=server_name,
        version=version,
        online=online,
        max_players=max_players,
        address=address,
        motd=motd,
    )

    buttons = []
    if ENABLE_MINECRAFT_COPY_IP:
        buttons.append([
            InlineKeyboardButton(text=get_text("minecraft.servers.buttons.copy_ip"), callback_data="mc:copy_ip"),
        ])
    buttons.extend([
        [
            InlineKeyboardButton(text=get_text("minecraft.servers.buttons.download_modpack"), url=modpack_url),
        ],
        [
            InlineKeyboardButton(text=get_text("minecraft.servers.buttons.refresh"), callback_data="cb_mc_servers"),
        ],
        [
            InlineKeyboardButton(text=get_text("minecraft.servers.buttons.back"), callback_data="nav:minecraft"),
        ],
    ])

    return Screen(text=text, reply_markup=InlineKeyboardMarkup(inline_keyboard=buttons))


def get_minecraft_profile_screen(
    nickname: str | None,
    username: str | None,
    telegram_id: int,
    has_active_session: bool,
    can_manage_whitelist: bool = True,
    full_name: str | None = None,
    phone_number: str | None = None,
) -> Screen:
    """Submodule B: 👤 Профиль игрока screen."""
    nick_display = f"<code>{nickname}</code>" if nickname else "<i>Не установлен</i>"
    fio_display = full_name or "<i>Не указано</i>"
    phone_display = f"<code>{phone_number}</code>" if phone_number else "<i>Не указан</i>"

    text = (
        "👤 <b>Профиль игрока Minecraft</b>\n\n"
        f"• <b>ФИО:</b> {fio_display}\n"
        f"• <b>Телефон:</b> {phone_display}\n"
        f"• <b>Minecraft Никнейм:</b> {nick_display}\n\n"
        "<i>Вы можете сменить игровой никнейм без потери прогресса и статуса вайтлиста:</i>"
    )

    buttons = [
        [
            InlineKeyboardButton(text="✏️ Сменить никнейм", callback_data="mc:change_nick"),
        ],
        [
            InlineKeyboardButton(text="⬅ Назад", callback_data="nav:minecraft"),
        ],
    ]

    return Screen(text=text, reply_markup=InlineKeyboardMarkup(inline_keyboard=buttons))


def get_minecraft_code_screen(pin: str, nickname: str) -> Screen:
    """Display generated 6-digit PIN code."""
    text = get_text("minecraft.code.text", pin=pin, nickname=nickname)

    buttons = [
        [
            InlineKeyboardButton(text=get_text("minecraft.code.buttons.new_code"), callback_data="mc:gen_code"),
        ],
        [
            InlineKeyboardButton(text=get_text("minecraft.code.buttons.back_profile"), callback_data="cb_mc_profile"),
        ],
    ]

    return Screen(text=text, reply_markup=InlineKeyboardMarkup(inline_keyboard=buttons))


def get_nickname_prompt_screen() -> Screen:
    """Prompt asking user to enter their Java Edition nickname."""
    text = get_text("minecraft.nickname_prompt.text")
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=get_text("minecraft.nickname_prompt.buttons.cancel"), callback_data="cb_mc_profile")],
        ]
    )
    return Screen(text=text, reply_markup=keyboard)


get_minecraft_prompt_nickname_screen = get_nickname_prompt_screen


def get_whitelist_success_screen(nickname: str, status_message: str = "Успешно синхронизировано в базе данных") -> Screen:
    """Screen shown upon successful whitelist addition."""
    text = get_text(
        "minecraft.whitelist_success.text",
        nickname=nickname,
        status_message=status_message,
        server_ip=settings.MINECRAFT_SERVER_IP,
    )
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=get_text("minecraft.whitelist_success.buttons.to_profile"), callback_data="cb_mc_profile")],
            [InlineKeyboardButton(text=get_text("minecraft.whitelist_success.buttons.to_menu"), callback_data="nav:minecraft")],
        ]
    )
    return Screen(text=text, reply_markup=keyboard)


def get_minecraft_friends_hub_screen(
    total_friends: int,
    online_friends: int,
    pending_requests_count: int,
) -> Screen:
    """Submodule C: 👥 Друзья hub screen."""
    text = get_text(
        "minecraft.friends.text",
        total_friends=total_friends,
        online_friends=online_friends,
        pending_requests_count=pending_requests_count,
    )

    buttons = [
        [
            InlineKeyboardButton(text=get_text("minecraft.friends.buttons.list"), callback_data="mc:friends_list"),
            InlineKeyboardButton(text=get_text("minecraft.friends.buttons.add"), callback_data="mc:add_friend"),
        ],
        [
            InlineKeyboardButton(
                text=get_text("minecraft.friends.buttons.requests", count=pending_requests_count),
                callback_data="mc:friend_requests",
            ),
        ],
        [
            InlineKeyboardButton(text=get_text("minecraft.friends.buttons.back"), callback_data="nav:minecraft"),
        ],
    ]

    return Screen(text=text, reply_markup=InlineKeyboardMarkup(inline_keyboard=buttons))


def get_minecraft_friends_list_screen(
    friends: list[dict],
    page: int = 1,
    page_size: int = 5,
) -> Screen:
    """Paginated friends list screen."""
    total_items = len(friends)
    total_pages = max(1, math.ceil(total_items / page_size))
    current_page = max(1, min(page, total_pages))

    start_idx = (current_page - 1) * page_size
    slice_items = friends[start_idx:start_idx + page_size]

    if not friends:
        body = "<i>У вас пока нет добавленных друзей. Нажмите «➕ Добавить друга», чтобы найти тиммейтов!</i>\n"
    else:
        lines = []
        for f in slice_items:
            nick = f.get("nickname", "Player")
            tag = f.get("telegram_tag", "@user")
            is_online = f.get("is_online", False)
            status_icon = "🟢" if is_online else "⚪"
            status_desc = "В сети" if is_online else "Не в сети"
            lines.append(f"• {status_icon} <b>{nick}</b> ({tag}) — <i>{status_desc}</i>")
        body = "\n".join(lines) + "\n"

    text = (
        "📜 <b>Список друзей Minecraft</b>\n\n"
        f"{body}\n"
        f"Страница: <b>{current_page} из {total_pages}</b> (Всего: {total_items})"
    )

    keyboard_rows: list[list[InlineKeyboardButton]] = []

    # Pagination buttons if multiple pages
    if total_pages > 1:
        prev_page = current_page - 1 if current_page > 1 else total_pages
        next_page = current_page + 1 if current_page < total_pages else 1
        keyboard_rows.append([
            InlineKeyboardButton(text="⬅️", callback_data=f"mc:friends_list:{prev_page}"),
            InlineKeyboardButton(text=f"· {current_page}/{total_pages} ·", callback_data="mc:noop"),
            InlineKeyboardButton(text="➡️", callback_data=f"mc:friends_list:{next_page}"),
        ])

    keyboard_rows.append([
        InlineKeyboardButton(text="➕ Добавить друга", callback_data="mc:add_friend"),
        InlineKeyboardButton(text="⬅ Назад к друзьям", callback_data="cb_mc_friends"),
    ])

    return Screen(text=text, reply_markup=InlineKeyboardMarkup(inline_keyboard=keyboard_rows))


def get_minecraft_add_friend_prompt_screen() -> Screen:
    """Prompt for friend username or nickname."""
    text = (
        "➕ <b>Добавление друга в Minecraft</b>\n\n"
        "Отправьте <b>@username</b> в Telegram или <b>Minecraft никнейм</b> вашего друга.\n\n"
        "Пример: <code>@alex_aitu</code> или <code>Alex_Crafter</code>"
    )
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="◀️ Отмена", callback_data="cb_mc_friends")],
        ]
    )
    return Screen(text=text, reply_markup=keyboard)


def get_minecraft_friend_requests_screen(requests: list[dict]) -> Screen:
    """Incoming friend requests screen with accept / decline actions."""
    if not requests:
        text = (
            "📥 <b>Входящие заявки в друзья</b>\n\n"
            "<i>У вас нет ожидающих заявок в друзья.</i>"
        )
        keyboard = InlineKeyboardMarkup(
            inline_keyboard=[
                [InlineKeyboardButton(text="⬅ Назад к друзьям", callback_data="cb_mc_friends")],
            ]
        )
        return Screen(text=text, reply_markup=keyboard)

    req_lines = [f"• <b>{r.get('from_nickname', 'Player')}</b> ({r.get('from_tag', '@user')})" for r in requests]
    text = (
        "📥 <b>Входящие заявки в друзья</b>\n\n"
        + "\n".join(req_lines)
        + "\n\nВыберите действие для каждой заявки:"
    )

    keyboard_rows: list[list[InlineKeyboardButton]] = []
    for req in requests:
        req_id = req["id"]
        from_nick = req.get("from_nickname", "Player")
        from_tag = req.get("from_tag", "@user")

        keyboard_rows.append([
            InlineKeyboardButton(text=f"👤 {from_nick} ({from_tag})", callback_data="mc:noop"),
        ])
        keyboard_rows.append([
            InlineKeyboardButton(text="✔ Принять", callback_data=f"mc:accept_req:{req_id}"),
            InlineKeyboardButton(text="✖ Отклонить", callback_data=f"mc:decline_req:{req_id}"),
        ])

    keyboard_rows.append([
        InlineKeyboardButton(text="⬅ Назад к друзьям", callback_data="cb_mc_friends"),
    ])

    return Screen(text=text, reply_markup=InlineKeyboardMarkup(inline_keyboard=keyboard_rows))


def get_minecraft_channel_screen(channel_url: str, chat_url: str) -> Screen:
    """Submodule D: 📢 Канал дисциплины screen."""
    text = (
        "📢 <b>Канал и чат дисциплины Minecraft</b>\n\n"
        "Присоединяйтесь к официальному сообществу <b>AITU Minecraft</b>:\n\n"
        "• Анонсы турниров, вайпов и технических работ\n"
        "• Голосования за новые моды и датапаки\n"
        "• Конкурсы лучших построек и призовые ивенты\n"
        "• Общение с куратором и поиск тиммейтов\n\n"
        "Нажмите кнопку ниже, чтобы перейти:"
    )

    buttons = [
        [
            InlineKeyboardButton(text="🔗 Перейти в канал", url=channel_url),
        ],
        [
            InlineKeyboardButton(text="💬 Чат игроков", url=chat_url),
        ],
        [
            InlineKeyboardButton(text="⬅ Назад", callback_data="nav:minecraft"),
        ],
    ]

    return Screen(text=text, reply_markup=InlineKeyboardMarkup(inline_keyboard=buttons))


def get_minecraft_status_screen(status_text: str) -> Screen:
    """Server status screen returning player list and ping info."""
    text = (
        "📊 <b>Статус сервера Minecraft</b>\n\n"
        f"{status_text}\n\n"
        "<i>Информация о сервере AITU Gaming Hub.</i>"
    )
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="🔄 Обновить", callback_data="cb_mc_servers")],
            [InlineKeyboardButton(text="◀️ Назад в Minecraft", callback_data="nav:minecraft")],
        ]
    )
    return Screen(text=text, reply_markup=keyboard)


def get_rules_screen() -> Screen:
    """Server rules and regulations screen."""
    text = (
        "📜 <b>Правила сервера AITU Minecraft</b>\n\n"
        "1. <b>Уважение:</b> запрещены оскорбления, буллинг и нецензурная лексика.\n"
        "2. <b>Честная игра:</b> любые чит-клиенты, X-Ray, макросы и боты строго запрещены (перманентный бан).\n"
        "3. <b>Гриферство:</b> запрещено разрушать чужие постройки и воровать ресурсы.\n"
        "4. <b>Нагрузка:</b> запрещены лаг-машины и бесконтрольное размножение мобов.\n"
        "5. <b>Один аккаунт:</b> одному студенту разрешен ровно один аккаунт в вайтлисте.\n\n"
        "<i>Нарушение правил ведет к блокировке в клубе и передаче информации куратору.</i>"
    )
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="◀️ Назад в Minecraft", callback_data="nav:minecraft")],
        ]
    )
    return Screen(text=text, reply_markup=keyboard)


def _server_status_badge(status: str | None) -> str:
    mapping = {
        "approved": "✅ В вайтлисте",
        "pending": "⏳ Ожидает одобрения",
        "rejected": "❌ Отклонено",
        "banned": "🚫 Заблокирован",
    }
    return mapping.get(status or "", "⚪ Не подана")


def get_minecraft_server_card_screen(server_slug: str, status: str | None) -> Screen:
    if server_slug == "northgrid-vanilla":
        title = "🌲 Vanilla+ (Paper 26.1)"
        ip = "mc.y-not-devs.com"
        version = "Paper 26.1 (Java + Bedrock)"
    else:
        title = "⚙️ Modded (Ascension of Ages)"
        ip = "mod.mc.y-not-devs.com:32849"
        version = "NeoForge 1.21.1"

    badge = _server_status_badge(status)
    text = (
        f"<b>{title}</b>\n\n"
        f"• <b>IP:</b> <code>{ip}</code>\n"
        f"• <b>Версия:</b> <code>{version}</code>\n"
        f"• <b>Статус доступа:</b> {badge}"
    )
    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="⬅ Назад", callback_data="nav:minecraft")],
        ]
    )
    return Screen(text=text, reply_markup=kb)


def get_minecraft_servers_apply_screen(access_map: dict[str, str]) -> Screen:
    rows = []
    for slug, info in settings.NORTHGRID_SERVERS.items():
        badge = _server_status_badge(access_map.get(slug))
        rows.append([
            InlineKeyboardButton(
                text=f"{info['name']} ({badge})",
                callback_data=f"mc:apply:{slug}",
            )
        ])
    rows.append([InlineKeyboardButton(text="⬅ Назад в Minecraft", callback_data="nav:minecraft")])
    return Screen(
        text=(
            "🌐 <b>Серверы NorthGrid Minecraft</b>\n\n"
            "Выберите сервер для подачи заявки в вайтлист.\n"
            "Данные вашего профиля (ФИО, группа, телефон) подтянутся автоматически:"
        ),
        reply_markup=InlineKeyboardMarkup(inline_keyboard=rows),
    )


def get_minecraft_platform_screen(server_slug: str) -> Screen:
    server_name = settings.NORTHGRID_SERVERS.get(server_slug, {}).get("name", server_slug)
    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="☕ Java Edition", callback_data="mc:plat:java"),
                InlineKeyboardButton(text="🪨 Bedrock Edition", callback_data="mc:plat:bedrock"),
            ],
            [InlineKeyboardButton(text="◀️ Отмена", callback_data="mc:apply_servers")],
        ]
    )
    return Screen(
        text=f"🎮 <b>Заявка на {server_name}</b>\n\nВыберите вашу платформу Minecraft:",
        reply_markup=kb,
    )


def get_minecraft_server_nick_prompt(server_slug: str, platform: str) -> Screen:
    server_name = settings.NORTHGRID_SERVERS.get(server_slug, {}).get("name", server_slug)
    note = " (префикс <code>.</code> для Floodgate добавится автоматически)" if platform == "bedrock" else ""
    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="◀️ Отмена", callback_data="mc:apply_servers")],
        ]
    )
    return Screen(
        text=(
            f"✏️ <b>Никнейм для {server_name} ({platform.upper()})</b>\n\n"
            f"Введите ваш игровой никнейм{note}:\n"
            f"<i>3–16 символов: латиница, цифры и _</i>"
        ),
        reply_markup=kb,
    )
