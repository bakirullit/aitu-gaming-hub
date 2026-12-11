"""Helpers for the Minecraft admin panel: IP masking, chart data, expired temp bans."""
from __future__ import annotations

import logging
import re
from datetime import datetime, timedelta
from typing import Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from common.models.minecraft_stats import MinecraftServerMetric
from common.models.user import User
from services.minecraft_stats_service import ensure_utc

logger = logging.getLogger("services.minecraft_admin_service")

# Audit summaries carry IPs as "IP: 1.2.3.4" (see /api/v1/mc/verify).
_IP_IN_TEXT = re.compile(r"(IP:\s*)([0-9A-Fa-f:.]+)")


def mask_ip(ip: str) -> str:
    ip = (ip or "").strip()
    if not ip:
        return ip
    if ":" in ip and ip.count(".") != 3:
        groups = [g for g in ip.split(":") if g]
        return ":".join(groups[:2]) + ":****" if groups else "****"
    parts = ip.split(".")
    if len(parts) == 4:
        return f"{parts[0]}.{parts[1]}.*.*"
    return "***"


def extract_ip(text: str) -> Optional[str]:
    match = _IP_IN_TEXT.search(text or "")
    return match.group(2) if match else None


def mask_ips_in_text(text: str) -> str:
    return _IP_IN_TEXT.sub(lambda m: m.group(1) + mask_ip(m.group(2)), text or "")


def present_text(text: str, can_view_ips: bool) -> str:
    return text if can_view_ips else mask_ips_in_text(text)


# --------------------------------------------------------------------------
# Charts
# --------------------------------------------------------------------------
CHART_RANGES = {
    "24h": (timedelta(hours=24), 5 * 60),
    "7d": (timedelta(days=7), 30 * 60),
}


async def get_metric_series(session: AsyncSession, server_id: str, range_key: str, now: datetime) -> dict:
    """Averages raw one-minute snapshots into buckets (5 min for 24 h, 30 min for 7 d)."""
    span, bucket_sec = CHART_RANGES.get(range_key, CHART_RANGES["24h"])
    since = now - span
    rows = (
        await session.execute(
            select(MinecraftServerMetric)
            .where(MinecraftServerMetric.server_id == server_id, MinecraftServerMetric.created_at >= since)
            .order_by(MinecraftServerMetric.created_at)
        )
    ).scalars().all()

    buckets: dict[int, dict] = {}
    for row in rows:
        ts = int(ensure_utc(row.created_at).timestamp())
        key = ts - ts % bucket_sec
        b = buckets.setdefault(key, {"tps": [], "mspt": [], "online": []})
        if row.tps is not None:
            b["tps"].append(row.tps)
        if row.mspt is not None:
            b["mspt"].append(row.mspt)
        b["online"].append(row.online_count or 0)

    def avg(values: list) -> Optional[float]:
        return round(sum(values) / len(values), 2) if values else None

    points = [
        {
            "t": datetime.fromtimestamp(key, tz=now.tzinfo).isoformat(),
            "tps": avg(b["tps"]),
            "mspt": avg(b["mspt"]),
            "online": max(b["online"]) if b["online"] else 0,
        }
        for key, b in sorted(buckets.items())
    ]
    tps_values = [r.tps for r in rows if r.tps is not None]
    return {
        "server_id": server_id,
        "range": range_key if range_key in CHART_RANGES else "24h",
        "bucket_sec": bucket_sec,
        "from": since.isoformat(),
        "to": now.isoformat(),
        "points": points,
        "summary": {
            "avg_tps": avg(tps_values),
            "min_tps": round(min(tps_values), 2) if tps_values else None,
            "peak_online": max((r.online_count or 0 for r in rows), default=0),
            "samples": len(rows),
        },
    }


# --------------------------------------------------------------------------
# Temporary bans
# --------------------------------------------------------------------------
async def release_expired_bans(session: AsyncSession, now: datetime) -> int:
    """Unbans players whose temporary ban has ended and tells the server (push_unban)."""
    from services.minecraft_access_service import unban_player

    expired_ids = list(
        (
            await session.execute(
                select(User.telegram_id).where(
                    User.is_banned.is_(True),
                    User.banned_until.is_not(None),
                    User.banned_until <= now,
                )
            )
        ).scalars().all()
    )
    for telegram_id in expired_ids:
        try:
            await unban_player(session, telegram_id, expired=True)
        except Exception:
            logger.exception("Failed to release expired ban for %s", telegram_id)
            await session.rollback()
    return len(expired_ids)


def describe_mod_result(ok: bool, msg: str) -> str:
    if ok:
        return "Доставлено на сервер"
    if msg == "HTTP 409":
        return "Игрок сейчас не в сети"
    if msg == "HTTP 404":
        return "Сервер пока не поддерживает это действие (нужна доработка плагина/мода)"
    if msg == "HTTP 401":
        return "Сервер отклонил ключ API (MC_SERVER_API_SECRET)"
    if "not configured" in (msg or ""):
        return "API сервера не настроено (MC_SERVER_API_URL / секрет)"
    return f"Сервер недоступен: {msg}"
