import html
import math
from datetime import datetime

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
    notice: str | None = None,
    can_reapply: bool = False,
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
    if notice:
        text = f"{notice}\n\n{text}"

    buttons = [
        [
            InlineKeyboardButton(text="🌲 Vanilla+ (Paper 26.1)", callback_data="mc:srv:northgrid-vanilla"),
        ],
        [
            InlineKeyboardButton(text="⚙️ Modded (Ascension of Ages)", callback_data="mc:srv:northgrid-modded"),
        ],
        [
            InlineKeyboardButton(text="📊 Статистика", callback_data="mc:stats"),
            InlineKeyboardButton(text="🏆 Топ игроков", callback_data="mc:top:week"),
        ],
        [
            InlineKeyboardButton(text="👤 Профиль", callback_data="cb_mc_profile"),
            InlineKeyboardButton(text="🔔 Уведомления", callback_data="mc:notify"),
        ],
    ]
    if can_reapply:
        buttons.append([InlineKeyboardButton(text="🔁 Подать заявку снова", callback_data="mc:reapply")])
    buttons.append([InlineKeyboardButton(text="⬅ Назад", callback_data="nav:disciplines")])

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
        ip = settings.NORTHGRID_SERVERS.get("northgrid-vanilla", {}).get("address", "vanilla.y-not-devs.com")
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


# --------------------------------------------------------------------------
# Statistics, leaderboard, notification settings, access requests
# --------------------------------------------------------------------------
def _fmt_dt(dt: datetime | None) -> str:
    # Kazakhstan is UTC+5 all year.
    if dt is None:
        return "—"
    from datetime import timedelta, timezone

    local = dt.astimezone(timezone(timedelta(hours=5)))
    return local.strftime("%d.%m.%Y %H:%M")


def get_minecraft_stats_screen(nickname: str | None, stats) -> Screen:
    """Player statistics. ``stats`` is services.minecraft_player_stats.PlayerStats."""
    from services.minecraft_player_stats import format_duration

    nick = html.escape(nickname) if nickname else "—"
    lines = [f"📊 <b>Статистика игрока</b> <code>{nick}</code>\n"]
    if not stats.sessions_count:
        lines.append("Вы ещё не заходили на серверы NorthGrid. Статистика появится после первой игры.")
    else:
        if stats.online_server:
            lines.append(f"🟢 Сейчас в игре: <b>{html.escape(stats.online_server)}</b>")
        elif stats.last_seen_at:
            last = f"{_fmt_dt(stats.last_seen_at)}"
            if stats.last_server:
                last += f" ({html.escape(stats.last_server)})"
            lines.append(f"🕓 Последний вход: {last}")
        lines += [
            "",
            f"• За 7 дней: <b>{format_duration(stats.week_sec)}</b>",
            f"• За 30 дней: <b>{format_duration(stats.month_sec)}</b>",
            f"• Всего: <b>{format_duration(stats.total_sec)}</b>",
            f"• Игровых сессий: <b>{stats.sessions_count}</b>",
        ]
        if stats.favorite_server:
            lines.append(f"• Любимый сервер: <b>{html.escape(stats.favorite_server)}</b>")
        if stats.week_rank:
            lines.append(f"\n🏆 Место в топе за 7 дней: <b>#{stats.week_rank}</b> из {stats.week_players}")

    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="🏆 Топ игроков", callback_data="mc:top:week")],
            [InlineKeyboardButton(text="🔄 Обновить", callback_data="mc:stats")],
            [InlineKeyboardButton(text="⬅ Назад", callback_data="nav:minecraft")],
        ]
    )
    return Screen(text="\n".join(lines), reply_markup=kb)


_MEDALS = {1: "🥇", 2: "🥈", 3: "🥉"}


def get_minecraft_top_screen(board) -> Screen:
    """Leaderboard by playtime. ``board`` is services.minecraft_player_stats.Leaderboard."""
    from services.minecraft_player_stats import PERIOD_LABELS, format_duration

    lines = [f"🏆 <b>Топ игроков NorthGrid</b> — {PERIOD_LABELS.get(board.period, board.period)}\n"]
    if not board.entries:
        lines.append("За этот период ещё никто не играл.")
    for e in board.entries:
        place = _MEDALS.get(e.rank, f"{e.rank}.")
        name = html.escape(e.name)
        if board.me and board.me.user_id == e.user_id:
            name = f"<u>{name}</u>"
        lines.append(f"{place} {name} — <b>{format_duration(e.seconds)}</b>")

    if board.me and board.me.rank > len(board.entries):
        lines.append(f"\n…\n{board.me.rank}. <u>{html.escape(board.me.name)}</u> — <b>{format_duration(board.me.seconds)}</b>")
    elif not board.me:
        lines.append("\n<i>Вас пока нет в этом топе — зайдите на сервер!</i>")

    tabs = []
    for period, label in (("week", "7 дней"), ("month", "30 дней"), ("all", "Всё время")):
        text = f"• {label} •" if period == board.period else label
        tabs.append(InlineKeyboardButton(text=text, callback_data=f"mc:top:{period}"))
    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            tabs,
            [InlineKeyboardButton(text="📊 Моя статистика", callback_data="mc:stats")],
            [InlineKeyboardButton(text="⬅ Назад", callback_data="nav:minecraft")],
        ]
    )
    return Screen(text="\n".join(lines), reply_markup=kb)


def get_minecraft_notify_settings_screen(friend_online: bool, server_restart: bool) -> Screen:
    def mark(flag: bool) -> str:
        return "✅" if flag else "⬜"

    text = (
        "🔔 <b>Уведомления Minecraft</b>\n\n"
        f"{mark(server_restart)} <b>Перезапуски серверов</b> — напишем, когда сервер уходит на рестарт и когда снова онлайн.\n\n"
        f"{mark(friend_online)} <b>Друг зашёл в игру</b> — не чаще раза в 30 минут на каждого друга."
    )
    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=f"{mark(server_restart)} Перезапуски серверов", callback_data="mc:notify:toggle:server_restart")],
            [InlineKeyboardButton(text=f"{mark(friend_online)} Друг зашёл в игру", callback_data="mc:notify:toggle:friend_online")],
            [InlineKeyboardButton(text="⬅ Назад", callback_data="nav:minecraft")],
        ]
    )
    return Screen(text=text, reply_markup=kb)


ACCESS_REASON_MAX_LEN = 300


def get_access_reason_prompt_text(step_label: str | None = "Шаг 4/4") -> str:
    prefix = f"{step_label}: " if step_label else ""
    return (
        "🎮 <b>Заявка в вайтлист NorthGrid</b>\n\n"
        f"{prefix}Коротко расскажите о себе для администратора: группа или курс, откуда узнали о сервере. "
        f"До {ACCESS_REASON_MAX_LEN} символов."
    )


def get_access_reason_prompt_markup() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[[InlineKeyboardButton(text="⏭ Пропустить", callback_data="mc:reason:skip")]]
    )


def get_access_status_notice(status: str | None, review_comment: str | None, retry_after_hours: int | None) -> str | None:
    """Notice shown on the Minecraft home screen for pending / rejected access requests."""
    if status == "pending":
        return "⏳ <b>Ваша заявка в вайтлист на рассмотрении.</b> Мы напишем, как только администратор ответит."
    if status == "rejected":
        text = "❌ <b>Заявка в вайтлист отклонена.</b>"
        if review_comment:
            text += f"\nПричина: {html.escape(review_comment)}"
        if retry_after_hours:
            text += f"\nПодать заявку снова можно через {retry_after_hours} ч."
        return text
    return None
