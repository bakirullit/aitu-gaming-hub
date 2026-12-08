import html
from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup
from common.dtos.screen import Screen
from common.models.audit import AuditLog

FILTER_LABELS = {
    "all": "📋 Все события",
    "registration": "🆕 Регистрации",
    "nickname": "✏️ Смена ников",
    "wl_auth": "🛡 Вайтлист и 2FA",
    "admin": "👑 Действия админов",
}

DOCKER_CONTAINERS = {
    "app": "🖥 Сайт / Бот (app)",
    "db": "🗄 База данных (db)",
    "redis": "⚡ Redis (redis)",
    "caddy": "🌐 Caddy (caddy)",
}


def get_audit_home_screen() -> Screen:
    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="📋 Все события", callback_data="audit:feed:all:0")],
            [
                InlineKeyboardButton(text="🆕 Регистрации", callback_data="audit:feed:registration:0"),
                InlineKeyboardButton(text="✏️ Смена ников", callback_data="audit:feed:nickname:0"),
            ],
            [
                InlineKeyboardButton(text="🛡 Вайтлист и 2FA", callback_data="audit:feed:wl_auth:0"),
                InlineKeyboardButton(text="👑 Действия админов", callback_data="audit:feed:admin:0"),
            ],
            [InlineKeyboardButton(text="🐳 Логи Docker", callback_data="audit:docker:menu")],
            [InlineKeyboardButton(text="◀️ Главное меню", callback_data="nav:home")],
        ]
    )
    return Screen(
        text=(
            "📋 <b>Журнал активности и аудита</b>\n\n"
            "Выберите категорию событий проекта или перейдите к техническим логам Docker-контейнеров:"
        ),
        reply_markup=kb,
    )


def get_audit_feed_screen(
    filter_key: str,
    logs: list[AuditLog],
    page: int,
    total: int,
    page_size: int = 8,
) -> Screen:
    title = FILTER_LABELS.get(filter_key, "📋 События")
    total_pages = max(1, (total + page_size - 1) // page_size)

    if not logs:
        body = "<i>Записей пока нет.</i>"
    else:
        lines = []
        for entry in logs:
            ts = entry.created_at.strftime("%d.%m %H:%M") if entry.created_at else "—"
            lines.append(f"• <code>{ts}</code> {html.escape(entry.summary)}")
        body = "\n".join(lines)

    nav_row = []
    if page > 0:
        nav_row.append(InlineKeyboardButton(text="◀️", callback_data=f"audit:feed:{filter_key}:{page - 1}"))
    nav_row.append(InlineKeyboardButton(text=f"{page + 1}/{total_pages}", callback_data="audit:noop"))
    if (page + 1) * page_size < total:
        nav_row.append(InlineKeyboardButton(text="▶️", callback_data=f"audit:feed:{filter_key}:{page + 1}"))

    rows = [
        nav_row,
        [
            InlineKeyboardButton(text="🔄 Обновить", callback_data=f"audit:feed:{filter_key}:{page}"),
            InlineKeyboardButton(text="⬅ Назад", callback_data="nav:audit"),
        ],
    ]
    return Screen(
        text=f"<b>{title}</b> (всего: {total})\n\n{body}",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=rows),
    )


def get_docker_containers_screen() -> Screen:
    rows = [
        [InlineKeyboardButton(text=label, callback_data=f"audit:docker:view:{alias}:all")]
        for alias, label in DOCKER_CONTAINERS.items()
    ]
    rows.append([InlineKeyboardButton(text="⬅ Назад", callback_data="nav:audit")])
    return Screen(
        text="🐳 <b>Технические логи Docker</b>\n\nВыберите контейнер для просмотра:",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=rows),
    )


def get_docker_logs_screen(alias: str, mode: str, log_text: str) -> Screen:
    label = DOCKER_CONTAINERS.get(alias, alias)
    mode_labels = {"all": "📄 Все", "errors": "🚨 Ошибки", "api": "🌐 API"}
    mode_title = mode_labels.get(mode, mode)

    safe_body = html.escape(log_text.strip() or "Логи по выбранному фильтру отсутствуют.")
    if len(safe_body) > 3400:
        safe_body = "...\n" + safe_body[-3400:]

    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="📄 Все", callback_data=f"audit:docker:view:{alias}:all"),
                InlineKeyboardButton(text="🚨 Ошибки", callback_data=f"audit:docker:view:{alias}:errors"),
                InlineKeyboardButton(text="🌐 API", callback_data=f"audit:docker:view:{alias}:api"),
            ],
            [
                InlineKeyboardButton(text="🔄 Обновить", callback_data=f"audit:docker:view:{alias}:{mode}"),
                InlineKeyboardButton(text="📥 Скачать .log", callback_data=f"audit:docker:dl:{alias}:{mode}"),
            ],
            [InlineKeyboardButton(text="⬅ Контейнеры", callback_data="audit:docker:menu")],
        ]
    )
    return Screen(
        text=f"🐳 <b>{label}</b> · {mode_title}\n\n<pre>{safe_body}</pre>",
        reply_markup=kb,
    )

