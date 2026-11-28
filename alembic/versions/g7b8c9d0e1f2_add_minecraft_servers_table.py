"""add minecraft_servers table

Revision ID: g7b8c9d0e1f2
Revises: f6a7b8c9d0e1
Create Date: 2026-11-29 00:47:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "g7b8c9d0e1f2"
down_revision: Union[str, None] = "f6a7b8c9d0e1"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "minecraft_servers",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("server_id", sa.String(length=64), nullable=False),
        sa.Column("name", sa.String(length=128), nullable=False),
        sa.Column("public_address", sa.String(length=255), nullable=False),
        sa.Column("game_host", sa.String(length=128), nullable=False),
        sa.Column("game_port", sa.Integer(), nullable=False, server_default="25565"),
        sa.Column("http_port", sa.Integer(), nullable=False, server_default="22287"),
        sa.Column("max_players", sa.Integer(), nullable=False, server_default="50"),
        sa.Column("version", sa.String(length=128), nullable=True),
        sa.Column("last_seen_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("server_id"),
    )
    op.create_index(op.f("ix_minecraft_servers_server_id"), "minecraft_servers", ["server_id"], unique=True)


def downgrade() -> None:
    op.drop_index(op.f("ix_minecraft_servers_server_id"), table_name="minecraft_servers")
    op.drop_table("minecraft_servers")

