"""add resume creator session resume reference and turn count

Revision ID: 8a31f42c91de
Revises: 7d8f4c1a2b3e
"""

from alembic import op
import sqlalchemy as sa


revision = "8a31f42c91de"
down_revision = "7d8f4c1a2b3e"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "resume_creator_sessions",
        sa.Column("resume_id", sa.UUID(), nullable=True),
    )

    op.add_column(
        "resume_creator_sessions",
        sa.Column(
            "turn_count",
            sa.Integer(),
            nullable=False,
            server_default="0",
        ),
    )

    op.create_index(
        "ix_resume_creator_sessions_resume_id",
        "resume_creator_sessions",
        ["resume_id"],
    )

    op.create_foreign_key(
        "fk_resume_creator_sessions_resume_id",
        "resume_creator_sessions",
        "resumes",
        ["resume_id"],
        ["id"],
        ondelete="SET NULL",
    )


def downgrade() -> None:
    op.drop_constraint(
        "fk_resume_creator_sessions_resume_id",
        "resume_creator_sessions",
        type_="foreignkey",
    )

    op.drop_index(
        "ix_resume_creator_sessions_resume_id",
        table_name="resume_creator_sessions",
    )

    op.drop_column(
        "resume_creator_sessions",
        "turn_count",
    )

    op.drop_column(
        "resume_creator_sessions",
        "resume_id",
    )
