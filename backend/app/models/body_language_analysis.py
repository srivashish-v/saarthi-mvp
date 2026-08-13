import uuid
from datetime import datetime

from sqlalchemy import String, DateTime, ForeignKey, Float, JSON
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class BodyLanguageAnalysis(Base):
    __tablename__ = "body_language_analyses"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )

    interview_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("interviews.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    interview_turn_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("interview_turns.id", ondelete="CASCADE"),
        nullable=True,
        index=True,
    )

    posture_score: Mapped[float | None] = mapped_column(
        Float,
        nullable=True,
    )

    eye_contact_score: Mapped[float | None] = mapped_column(
        Float,
        nullable=True,
    )

    movement_score: Mapped[float | None] = mapped_column(
        Float,
        nullable=True,
    )

    presence_score: Mapped[float | None] = mapped_column(
        Float,
        nullable=True,
    )

    confidence_signal: Mapped[float | None] = mapped_column(
        Float,
        nullable=True,
    )

    analysis_version: Mapped[str | None] = mapped_column(
        String(50),
        nullable=True,
    )

    analysis_data: Mapped[dict | None] = mapped_column(
        JSON,
        nullable=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.utcnow,
        nullable=False,
    )

    interview = relationship("Interview")

    interview_turn = relationship("InterviewTurn")