"""reconcile existing interview and assessment schema

Revision ID: 9d2f4b6c8e10
Revises: bcb2def1a4af
Create Date: 2026-08-13 19:00:00.000000

This migration is intentionally a no-op.

The database already contains the interview, SKEELY,
voice-analysis, integrity, and coding-assessment tables.
Those tables are being adopted into the current Alembic
history without recreating or modifying them.
"""

from alembic import op


revision = "9d2f4b6c8e10"
down_revision = "bcb2def1a4af"
branch_labels = None
depends_on = None


def upgrade() -> None:
    pass


def downgrade() -> None:
    pass