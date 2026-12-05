"""add mc_server_access table

Revision ID: k1f2a3b4c5d6
Revises: j0e1f2a3b4c5
Create Date: 2026-12-06 03:50:00.000000

"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa


revision: str = "k1f2a3b4c5d6"
down_revision: Union[str, None] = "j0e1f2a3b4c5"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "mc_server_access",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("user_id", sa.BigInteger(), nullable=False),
        sa.Column("server_slug", sa.String(length=50), nullable=False),
        sa.Column("platform", sa.String(length=10), nullable=False),
        sa.Column("mc_nickname", sa.String(length=32), nullable=False),
        sa.Column("status", sa.String(length=15), nullable=False),
        sa.Column("reviewed_by", sa.BigInteger(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["user_id"], ["users.telegram_id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("user_id", "server_slug", name="uq_mc_server_access_user_slug"),
    )
    op.create_index("ix_mc_server_access_user_id", "mc_server_access", ["user_id"], unique=False)
    op.create_index("ix_mc_server_access_server_slug", "mc_server_access", ["server_slug"], unique=False)
    op.create_index("ix_mc_server_access_mc_nickname", "mc_server_access", ["mc_nickname"], unique=False)


def downgrade() -> None:
    op.drop_index("ix_mc_server_access_mc_nickname", table_name="mc_server_access")
    op.drop_index("ix_mc_server_access_server_slug", table_name="mc_server_access")
    op.drop_index("ix_mc_server_access_user_id", table_name="mc_server_access")
    op.drop_table("mc_server_access")

