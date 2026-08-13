"""create resume creator sessions

Revision ID: 7d8f4c1a2b3e
Revises: 9d2f4b6c8e10
Create Date: 2026-08-13 18:45:00.000000

"""

from alembic import op
import sqlalchemy as sa


revision = "7d8f4c1a2b3e"
down_revision = "9d2f4b6c8e10"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "resume_creator_sessions",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("user_id", sa.UUID(), nullable=False),
        sa.Column(
            "status",
            sa.String(length=30),
            nullable=False,
            server_default="active",
        ),
        sa.Column(
            "messages",
            sa.JSON(),
            nullable=False,
            server_default=sa.text("'[]'::json"),
        ),
        sa.Column(
            "structured_data",
            sa.JSON(),
            nullable=False,
            server_default=sa.text("'{}'::json"),
        ),
        sa.Column(
            "missing_information",
            sa.JSON(),
            nullable=False,
            server_default=sa.text("'[]'::json"),
        ),
        sa.Column("readiness_score", sa.Float(), nullable=True),
        sa.Column("readiness_analysis", sa.JSON(), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(
            ["user_id"],
            ["users.id"],
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id"),
    )

    op.create_index(
        "ix_resume_creator_sessions_user_id",
        "resume_creator_sessions",
        ["user_id"],
    )


def downgrade() -> None:
    op.drop_index(
        "ix_resume_creator_sessions_user_id",
        table_name="resume_creator_sessions",
    )

    op.drop_table("resume_creator_sessions")