import uuid
from datetime import datetime

from sqlalchemy import String, DateTime, ForeignKey, Float, Integer, JSON
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class VoiceAnalysis(Base):
    __tablename__ = "voice_analyses"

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

    speaking_speed: Mapped[float | None] = mapped_column(
        Float,
        nullable=True,
    )

    filler_word_count: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
    )

    pause_count: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
    )

    clarity_score: Mapped[float | None] = mapped_column(
        Float,
        nullable=True,
    )

    tone_score: Mapped[float | None] = mapped_column(
        Float,
        nullable=True,
    )

    communication_score: Mapped[float | None] = mapped_column(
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