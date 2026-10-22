"""add_open_sunday_passed_tournament

Revision ID: f6a7b8c9d0e1
Revises: e5f6a7b8c9d0
Create Date: 2026-10-22 17:35:00.000000

"""
from typing import Sequence, Union
from datetime import date, datetime, timezone
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'f6a7b8c9d0e1'
down_revision: Union[str, None] = 'e5f6a7b8c9d0'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    conn = op.get_bind()
    # Check if the tournament already exists
    result = conn.execute(
        sa.text("SELECT id FROM tournament_bookings WHERE title = :title"),
        {"title": "Open Sunday Tournament CS2 2v2"}
    ).fetchone()

    if not result:
        # Check if head admin 8397516760 exists for creator_id
        admin_res = conn.execute(
            sa.text("SELECT telegram_id FROM users WHERE telegram_id = 8397516760")
        ).fetchone()
        creator_id = 8397516760 if admin_res else None

        conn.execute(
            sa.text("""
                INSERT INTO tournament_bookings (
                    creator_id,
                    discipline,
                    title,
                    booking_date,
                    event_format,
                    rulebook_url,
                    status,
                    created_at,
                    updated_at
                ) VALUES (
                    :creator_id,
                    'CS2',
                    'Open Sunday Tournament CS2 2v2',
                    '2026-10-18',
                    'hybrid_single_elim_2x2',
                    'https://challonge.com/aitu_gaming',
                    'APPROVED',
                    NOW(),
                    NOW()
                )
            """),
            {"creator_id": creator_id}
        )


def downgrade() -> None:
    conn = op.get_bind()
    conn.execute(
        sa.text("DELETE FROM tournament_bookings WHERE title = :title"),
        {"title": "Open Sunday Tournament CS2 2v2"}
    )
