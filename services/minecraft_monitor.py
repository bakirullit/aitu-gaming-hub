"""Background monitor for Minecraft servers, started from the application lifespan.

Every MONITOR_INTERVAL_SEC it:
* stores a telemetry snapshot (TPS / MSPT / online) per server for the admin charts;
* closes play sessions left open by servers that stopped sending heartbeats;
* lifts temporary bans that have expired (and tells the server);
* sends alerts to the admin chat (see services.minecraft_alerts).
Once an hour it deletes telemetry older than METRICS_RETENTION_DAYS.

The app runs a single uvicorn worker (see Dockerfile), so one loop per process is enough.
"""
from __future__ import annotations

import asyncio
import logging
from typing import Any, Callable

from services.minecraft_admin_service import release_expired_bans
from services.minecraft_alerts import run_alert_checks
from services.minecraft_stats_service import (
    close_stale_sessions,
    prune_old_metrics,
    record_metrics_snapshot,
    utcnow,
)

logger = logging.getLogger("services.minecraft_monitor")

MONITOR_INTERVAL_SEC = 60
PRUNE_EVERY_TICKS = 60


async def run_monitor_tick(session_factory: Callable[[], Any], tick: int) -> None:
    now = utcnow()
    async with session_factory() as session:
        await close_stale_sessions(session, now, reason="startup_cleanup" if tick == 0 else "heartbeat_gap")
    async with session_factory() as session:
        await record_metrics_snapshot(session, now)
    async with session_factory() as session:
        released = await release_expired_bans(session, now)
        if released:
            logger.info("Released %s expired Minecraft bans", released)
    async with session_factory() as session:
        await run_alert_checks(session, now)
    if tick % PRUNE_EVERY_TICKS == 0:
        async with session_factory() as session:
            removed = await prune_old_metrics(session, now)
            if removed:
                logger.info("Pruned %s old Minecraft telemetry rows", removed)


async def run_minecraft_monitor(session_factory: Callable[[], Any], interval: float = MONITOR_INTERVAL_SEC) -> None:
    tick = 0
    logger.info("Minecraft monitor started (interval=%ss)", interval)
    while True:
        try:
            await run_monitor_tick(session_factory, tick)
        except asyncio.CancelledError:
            raise
        except Exception:
            # Never let one failed tick (DB hiccup) kill the loop.
            logger.exception("Minecraft monitor tick failed")
        tick += 1
        await asyncio.sleep(interval)
