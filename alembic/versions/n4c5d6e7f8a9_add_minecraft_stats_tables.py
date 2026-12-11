"""add minecraft play sessions, server metrics, backups, notification prefs, access request fields

Revision ID: n4c5d6e7f8a9
Revises: m3b4c5d6e7f8
Create Date: 2026-12-11 12:00:00.000000

"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa


revision: str = "n4c5d6e7f8a9"
down_revision: Union[str, None] = "m3b4c5d6e7f8"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "mc_play_sessions",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("server_id", sa.String(length=64), nullable=False),
        sa.Column("player_uuid", sa.String(length=36), nullable=False),
        sa.Column("mc_nickname", sa.String(length=32), nullable=True),
        sa.Column("user_id", sa.BigInteger(), nullable=True),
        sa.Column("started_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("ended_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("duration_sec", sa.Integer(), nullable=True),
        sa.Column("source", sa.String(length=16), nullable=False),
        sa.Column("end_reason", sa.String(length=32), nullable=True),
        sa.ForeignKeyConstraint(["user_id"], ["users.telegram_id"], ondelete="SET NULL"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_mc_play_sessions_player_uuid", "mc_play_sessions", ["player_uuid"], unique=False)
    op.create_index("ix_mc_play_sessions_server_open", "mc_play_sessions", ["server_id", "ended_at"], unique=False)
    op.create_index("ix_mc_play_sessions_user_started", "mc_play_sessions", ["user_id", "started_at"], unique=False)

    op.create_table(
        "mc_server_metrics",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("server_id", sa.String(length=64), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("tps", sa.Float(), nullable=True),
        sa.Column("mspt", sa.Float(), nullable=True),
        sa.Column("online_count", sa.Integer(), nullable=False),
        sa.Column("max_players", sa.Integer(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_mc_server_metrics_created_at", "mc_server_metrics", ["created_at"], unique=False)
    op.create_index("ix_mc_server_metrics_server_created", "mc_server_metrics", ["server_id", "created_at"], unique=False)

    op.create_table(
        "mc_backups",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("server_id", sa.String(length=64), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("status", sa.String(length=16), nullable=False),
        sa.Column("size_mb", sa.Float(), nullable=True),
        sa.Column("message", sa.String(length=500), nullable=True),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_mc_backups_server_created", "mc_backups", ["server_id", "created_at"], unique=False)

    op.create_table(
        "mc_notification_prefs",
        sa.Column("user_id", sa.BigInteger(), autoincrement=False, nullable=False),
        sa.Column("friend_online", sa.Boolean(), nullable=False),
        sa.Column("server_restart", sa.Boolean(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["user_id"], ["users.telegram_id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("user_id"),
    )

    op.add_column("mc_server_access", sa.Column("request_reason", sa.String(length=300), nullable=True))
    op.add_column("mc_server_access", sa.Column("review_comment", sa.String(length=300), nullable=True))
    op.add_column("mc_server_access", sa.Column("reviewed_at", sa.DateTime(timezone=True), nullable=True))


def downgrade() -> None:
    op.drop_column("mc_server_access", "reviewed_at")
    op.drop_column("mc_server_access", "review_comment")
    op.drop_column("mc_server_access", "request_reason")
    op.drop_table("mc_notification_prefs")
    op.drop_index("ix_mc_backups_server_created", table_name="mc_backups")
    op.drop_table("mc_backups")
    op.drop_index("ix_mc_server_metrics_server_created", table_name="mc_server_metrics")
    op.drop_index("ix_mc_server_metrics_created_at", table_name="mc_server_metrics")
    op.drop_table("mc_server_metrics")
    op.drop_index("ix_mc_play_sessions_user_started", table_name="mc_play_sessions")
    op.drop_index("ix_mc_play_sessions_server_open", table_name="mc_play_sessions")
    op.drop_index("ix_mc_play_sessions_player_uuid", table_name="mc_play_sessions")
    op.drop_table("mc_play_sessions")
