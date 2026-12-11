"""add audit_logs.target_tg_id for player moderation history

Revision ID: o5d6e7f8a9b0
Revises: n4c5d6e7f8a9
Create Date: 2026-12-11 18:00:00.000000

"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa


revision: str = "o5d6e7f8a9b0"
down_revision: Union[str, None] = "n4c5d6e7f8a9"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("audit_logs", sa.Column("target_tg_id", sa.BigInteger(), nullable=True))
    op.create_index("ix_audit_logs_target_tg_id", "audit_logs", ["target_tg_id"])


def downgrade() -> None:
    op.drop_index("ix_audit_logs_target_tg_id", table_name="audit_logs")
    op.drop_column("audit_logs", "target_tg_id")
