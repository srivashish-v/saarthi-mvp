import uuid
from datetime import datetime

from sqlalchemy import String, DateTime, ForeignKey, Integer, Float, JSON, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class ResumeCreatorSession(Base):
    __tablename__ = "resume_creator_sessions"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )

    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    resume_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("resumes.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )

    status: Mapped[str] = mapped_column(
        String(30), nullable=False, default="active"
    )

    structured_data: Mapped[dict] = mapped_column(
        JSON, nullable=False, default=dict
    )

    missing_information: Mapped[list] = mapped_column(
        JSON, nullable=False, default=list
    )

    readiness_score: Mapped[float | None] = mapped_column(
        Float, nullable=True
    )

    readiness_analysis: Mapped[dict | None] = mapped_column(
        JSON, nullable=True
    )

    messages: Mapped[list] = mapped_column(
        JSON, nullable=False, default=list
    )

    turn_count: Mapped[int] = mapped_column(
        Integer, nullable=False, default=0
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, nullable=False
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow,
        onupdate=datetime.utcnow, nullable=False
    )

    user = relationship("User")
    resume = relationship("Resume")
