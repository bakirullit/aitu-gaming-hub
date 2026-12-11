from datetime import datetime, timezone
from sqlalchemy import BigInteger, DateTime, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column
from common.database.base import Base


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        index=True,
        nullable=False,
    )
    category: Mapped[str] = mapped_column(String(32), index=True, nullable=False)
    actor_tg_id: Mapped[int | None] = mapped_column(BigInteger, index=True, nullable=True)
    # The player an admin action was applied to (ban, kick, message, whitelist decision).
    target_tg_id: Mapped[int | None] = mapped_column(BigInteger, index=True, nullable=True)
    actor_name: Mapped[str | None] = mapped_column(String(128), nullable=True)
    mc_nickname: Mapped[str | None] = mapped_column(String(32), index=True, nullable=True)
    summary: Mapped[str] = mapped_column(Text, nullable=False)

    def __repr__(self) -> str:
        return f"<AuditLog id={self.id} category='{self.category}' actor={self.actor_tg_id}>"

