"""add visual payload to content cards

Revision ID: 0002_visual_payload
Revises: 0001_initial
Create Date: 2026-12-28
"""

from alembic import op

revision = "0002_visual_payload"
down_revision = "0001_initial"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute("ALTER TABLE content_cards ADD COLUMN IF NOT EXISTS visual_payload JSONB")


def downgrade() -> None:
    op.execute("ALTER TABLE content_cards DROP COLUMN IF EXISTS visual_payload")
