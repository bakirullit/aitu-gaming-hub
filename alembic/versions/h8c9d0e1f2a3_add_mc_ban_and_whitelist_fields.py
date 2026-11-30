"""add mc ban and whitelist fields to users

Revision ID: h8c9d0e1f2a3
Revises: g7b8c9d0e1f2
Create Date: 2026-11-30 12:55:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "h8c9d0e1f2a3"
down_revision: Union[str, None] = "g7b8c9d0e1f2"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("users", sa.Column("is_whitelisted", sa.Boolean(), server_default=sa.text("false"), nullable=False))
    op.add_column("users", sa.Column("is_banned", sa.Boolean(), server_default=sa.text("false"), nullable=False))
    op.add_column("users", sa.Column("ban_reason", sa.String(length=255), nullable=True))
    op.add_column("users", sa.Column("banned_until", sa.DateTime(timezone=True), nullable=True))
    op.create_index(op.f("ix_users_minecraft_nickname"), "users", ["minecraft_nickname"], unique=True)

    # Backfill is_whitelisted from active minecraft_whitelist entries
    op.execute(
        """
        UPDATE users
        SET is_whitelisted = true
        WHERE telegram_id IN (
            SELECT user_id FROM minecraft_whitelist WHERE is_active = true
        )
        """
    )


def downgrade() -> None:
    op.drop_index(op.f("ix_users_minecraft_nickname"), table_name="users")
    op.drop_column("users", "banned_until")
    op.drop_column("users", "ban_reason")
    op.drop_column("users", "is_banned")
    op.drop_column("users", "is_whitelisted")

