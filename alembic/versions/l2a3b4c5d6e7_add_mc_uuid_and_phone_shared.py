"""add mc_uuid and is_phone_shared to users

Revision ID: l2a3b4c5d6e7
Revises: k1f2a3b4c5d6
Create Date: 2026-12-08 00:00:00.000000

"""
import hashlib
import uuid
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa


revision: str = "l2a3b4c5d6e7"
down_revision: Union[str, None] = "k1f2a3b4c5d6"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def _offline_uuid(nickname: str) -> str:
    raw = hashlib.md5(f"OfflinePlayer:{nickname}".encode("utf-8")).digest()
    b = bytearray(raw)
    b[6] = (b[6] & 0x0F) | 0x30
    b[8] = (b[8] & 0x3F) | 0x80
    return str(uuid.UUID(bytes=bytes(b)))


def upgrade() -> None:
    op.add_column("users", sa.Column("mc_uuid", sa.String(length=36), nullable=True))
    op.create_index("ix_users_mc_uuid", "users", ["mc_uuid"], unique=False)
    op.add_column(
        "users",
        sa.Column("is_phone_shared", sa.Boolean(), server_default=sa.text("false"), nullable=False),
    )

    conn = op.get_bind()
    rows = conn.execute(
        sa.text("SELECT telegram_id, minecraft_nickname FROM users WHERE minecraft_nickname IS NOT NULL AND minecraft_nickname != ''")
    ).fetchall()
    for tg_id, nick in rows:
        conn.execute(
            sa.text("UPDATE users SET mc_uuid = :mc_uuid WHERE telegram_id = :tg_id"),
            {"mc_uuid": _offline_uuid(nick), "tg_id": tg_id},
        )


def downgrade() -> None:
    op.drop_column("users", "is_phone_shared")
    op.drop_index("ix_users_mc_uuid", table_name="users")
    op.drop_column("users", "mc_uuid")

