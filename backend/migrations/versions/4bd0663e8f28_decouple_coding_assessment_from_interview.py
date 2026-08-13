"""decouple coding assessment from interview

Revision ID: 4bd0663e8f28
Revises: 46cd2b2a2a34
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


revision: str = "4bd0663e8f28"
down_revision: Union[str, Sequence[str], None] = "46cd2b2a2a34"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:

    # ---------------------------------------------------------
    # 1. Add user_id as nullable temporarily
    # ---------------------------------------------------------

    op.add_column(
        "coding_assessments",
        sa.Column(
            "user_id",
            postgresql.UUID(as_uuid=True),
            nullable=True,
        ),
    )

    # ---------------------------------------------------------
    # 2. Populate user_id from the existing interview relation
    # ---------------------------------------------------------

    op.execute(
        """
        UPDATE coding_assessments AS ca
        SET user_id = i.user_id
        FROM interviews AS i
        WHERE ca.interview_id = i.id
        """
    )

    # ---------------------------------------------------------
    # 3. Make user_id mandatory
    # ---------------------------------------------------------

    op.alter_column(
        "coding_assessments",
        "user_id",
        nullable=False,
    )

    # ---------------------------------------------------------
    # 4. Index user_id
    # ---------------------------------------------------------

    op.create_index(
        "ix_coding_assessments_user_id",
        "coding_assessments",
        ["user_id"],
    )

    # ---------------------------------------------------------
    # 5. Foreign key to users
    # ---------------------------------------------------------

    op.create_foreign_key(
        "fk_coding_assessments_user_id",
        "coding_assessments",
        "users",
        ["user_id"],
        ["id"],
        ondelete="CASCADE",
    )

    # ---------------------------------------------------------
    # 6. Remove dependency on interview
    # ---------------------------------------------------------

    op.drop_constraint(
        "coding_assessments_interview_id_fkey",
        "coding_assessments",
        type_="foreignkey",
    )

    op.drop_index(
        "ix_coding_assessments_interview_id",
        table_name="coding_assessments",
    )

    op.drop_column(
        "coding_assessments",
        "interview_id",
    )


def downgrade() -> None:

    # Re-create interview_id as nullable first.
    op.add_column(
        "coding_assessments",
        sa.Column(
            "interview_id",
            postgresql.UUID(as_uuid=True),
            nullable=True,
        ),
    )

    # Restore interview relation where possible.
    # There is no deterministic interview to restore if an assessment
    # was created independently, so only existing matching relationships
    # can be restored.
    op.create_index(
        "ix_coding_assessments_interview_id",
        "coding_assessments",
        ["interview_id"],
        unique=True,
    )

    op.create_foreign_key(
        "coding_assessments_interview_id_fkey",
        "coding_assessments",
        "interviews",
        ["interview_id"],
        ["id"],
        ondelete="CASCADE",
    )

    op.drop_constraint(
        "fk_coding_assessments_user_id",
        "coding_assessments",
        type_="foreignkey",
    )

    op.drop_index(
        "ix_coding_assessments_user_id",
        table_name="coding_assessments",
    )

    op.drop_column(
        "coding_assessments",
        "user_id",
    )