"""Mentor-trainee relationship and feedback models."""

from datetime import datetime
from enum import Enum as PyEnum
from typing import Optional
from sqlalchemy import String, Boolean, DateTime, ForeignKey, Text, Enum, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class FeedbackType(str, PyEnum):
    """Feedback type enum."""
    GENERAL = "general"
    ASSIGNMENT = "assignment"
    ASSESSMENT = "assessment"
    PROGRESS = "progress"


class MentorTrainee(Base):
    """Mentor-trainee assignment model."""

    __tablename__ = "mentor_trainee"
    __table_args__ = (
        UniqueConstraint("mentor_id", "trainee_id", name="uq_mentor_trainee"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    mentor_id: Mapped[int] = mapped_column(ForeignKey("user.id", ondelete="CASCADE"), index=True)
    trainee_id: Mapped[int] = mapped_column(ForeignKey("user.id", ondelete="CASCADE"), index=True)
    tenant_id: Mapped[int] = mapped_column(ForeignKey("tenant.id", ondelete="CASCADE"), index=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    assigned_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    deactivated_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)

    mentor: Mapped["User"] = relationship("User", foreign_keys=[mentor_id], lazy="joined")
    trainee: Mapped["User"] = relationship("User", foreign_keys=[trainee_id], lazy="joined")
    tenant: Mapped["Tenant"] = relationship("Tenant", lazy="select")

    def __repr__(self) -> str:
        return f"<MentorTrainee(mentor_id={self.mentor_id}, trainee_id={self.trainee_id})>"


class MentorFeedback(Base):
    """Mentor feedback model."""

    __tablename__ = "mentor_feedback"

    id: Mapped[int] = mapped_column(primary_key=True)
    mentor_id: Mapped[int] = mapped_column(ForeignKey("user.id", ondelete="CASCADE"), index=True)
    trainee_id: Mapped[int] = mapped_column(ForeignKey("user.id", ondelete="CASCADE"), index=True)
    tenant_id: Mapped[int] = mapped_column(ForeignKey("tenant.id", ondelete="CASCADE"), index=True)
    feedback_type: Mapped[str] = mapped_column(
        Enum(FeedbackType, name="feedbacktype", create_constraint=False, native_enum=False),
        default=FeedbackType.GENERAL
    )
    content: Mapped[str] = mapped_column(Text)
    is_private: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, index=True)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow
    )

    mentor: Mapped["User"] = relationship("User", foreign_keys=[mentor_id], lazy="joined")
    trainee: Mapped["User"] = relationship("User", foreign_keys=[trainee_id], lazy="joined")
    tenant: Mapped["Tenant"] = relationship("Tenant", lazy="select")

    def __repr__(self) -> str:
        return f"<MentorFeedback(id={self.id}, mentor_id={self.mentor_id}, trainee_id={self.trainee_id})>"
