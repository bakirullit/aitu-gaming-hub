"""Minecraft play statistics, server telemetry history, backups and player notification preferences."""
from datetime import datetime, timezone

from sqlalchemy import BigInteger, Boolean, DateTime, Float, ForeignKey, Index, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from common.database.base import Base


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


class MinecraftPlaySession(Base):
    """One continuous stay of a player on a server (join -> quit)."""
    __tablename__ = "mc_play_sessions"
    __table_args__ = (
        Index("ix_mc_play_sessions_server_open", "server_id", "ended_at"),
        Index("ix_mc_play_sessions_user_started", "user_id", "started_at"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    server_id: Mapped[str] = mapped_column(String(64), nullable=False)
    player_uuid: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    mc_nickname: Mapped[str | None] = mapped_column(String(32), nullable=True)
    user_id: Mapped[int | None] = mapped_column(
        BigInteger,
        ForeignKey("users.telegram_id", ondelete="SET NULL"),
        nullable=True,
    )
    started_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow, nullable=False)
    ended_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    duration_sec: Mapped[int | None] = mapped_column(Integer, nullable=True)
    # "event" (player_join/player_quit pushed by the server) or "heartbeat" (diff of heartbeats)
    source: Mapped[str] = mapped_column(String(16), default="heartbeat", nullable=False)
    # quit | server_stopping | server_started | heartbeat_gap | startup_cleanup | rejoin | offline
    end_reason: Mapped[str | None] = mapped_column(String(32), nullable=True)

    def __repr__(self) -> str:
        return f"<MinecraftPlaySession {self.server_id} {self.mc_nickname} {self.started_at}->{self.ended_at}>"


class MinecraftServerMetric(Base):
    """Per-minute snapshot of server telemetry (TPS, MSPT, online)."""
    __tablename__ = "mc_server_metrics"
    __table_args__ = (Index("ix_mc_server_metrics_server_created", "server_id", "created_at"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    server_id: Mapped[str] = mapped_column(String(64), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow, index=True, nullable=False)
    tps: Mapped[float | None] = mapped_column(Float, nullable=True)
    mspt: Mapped[float | None] = mapped_column(Float, nullable=True)
    online_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    max_players: Mapped[int] = mapped_column(Integer, default=0, nullable=False)


class MinecraftBackup(Base):
    """World backup report pushed by the server (event backup_completed)."""
    __tablename__ = "mc_backups"
    __table_args__ = (Index("ix_mc_backups_server_created", "server_id", "created_at"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    server_id: Mapped[str] = mapped_column(String(64), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow, nullable=False)
    status: Mapped[str] = mapped_column(String(16), default="success", nullable=False)  # success | failed
    size_mb: Mapped[float | None] = mapped_column(Float, nullable=True)
    message: Mapped[str | None] = mapped_column(String(500), nullable=True)


class MinecraftNotificationPrefs(Base):
    """Per-user Minecraft notification switches. Missing row = defaults."""
    __tablename__ = "mc_notification_prefs"

    user_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("users.telegram_id", ondelete="CASCADE"),
        primary_key=True,
        autoincrement=False,
    )
    friend_online: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    server_restart: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=_utcnow, onupdate=_utcnow, nullable=False
    )

    DEFAULT_FRIEND_ONLINE = False
    DEFAULT_SERVER_RESTART = True
