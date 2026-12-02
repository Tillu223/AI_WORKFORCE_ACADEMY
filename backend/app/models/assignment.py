"""Assignment and submission models."""

from datetime import datetime
from typing import Optional
from sqlalchemy import String, DateTime, Boolean, Text, Integer, ForeignKey, Float
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Assignment(Base):
    """Assignment model."""

    __tablename__ = "assignment"

    id: Mapped[int] = mapped_column(primary_key=True)
    lesson_id: Mapped[Optional[int]] = mapped_column(ForeignKey("lesson.id", ondelete="SET NULL"), nullable=True)
    tenant_id: Mapped[int] = mapped_column(ForeignKey("tenant.id", ondelete="CASCADE"))
    title: Mapped[str] = mapped_column(String(255), index=True)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    instructions: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    assignment_type: Mapped[str] = mapped_column(String(50), default="exercise")
    max_score: Mapped[int] = mapped_column(Integer, default=100)
    due_date: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    is_published: Mapped[bool] = mapped_column(Boolean, default=False)
    allow_late_submission: Mapped[bool] = mapped_column(Boolean, default=True)
    late_penalty_percent: Mapped[float] = mapped_column(Float, default=0.0)
    created_by: Mapped[int] = mapped_column(ForeignKey("user.id", ondelete="SET NULL"), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow
    )

    submissions: Mapped[list["UserAssignment"]] = relationship("UserAssignment", back_populates="assignment")

    def __repr__(self) -> str:
        return f"<Assignment(id={self.id}, title={self.title})>"


class UserAssignment(Base):
    """User assignment tracking model."""

    __tablename__ = "user_assignment"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("user.id", ondelete="CASCADE"))
    assignment_id: Mapped[int] = mapped_column(ForeignKey("assignment.id", ondelete="CASCADE"))
    tenant_id: Mapped[int] = mapped_column(ForeignKey("tenant.id", ondelete="CASCADE"))
    status: Mapped[str] = mapped_column(String(50), default="assigned")
    score: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    max_score: Mapped[int] = mapped_column(Integer, default=100)
    feedback: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    is_submitted: Mapped[bool] = mapped_column(Boolean, default=False)
    is_graded: Mapped[bool] = mapped_column(Boolean, default=False)
    assigned_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    submitted_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    graded_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    graded_by: Mapped[Optional[int]] = mapped_column(ForeignKey("user.id", ondelete="SET NULL"), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow
    )

    user: Mapped["User"] = relationship("User", foreign_keys=[user_id])
    assignment: Mapped["Assignment"] = relationship("Assignment", back_populates="submissions")
    grader: Mapped[Optional["User"]] = relationship("User", foreign_keys=[graded_by])

    def __repr__(self) -> str:
        return f"<UserAssignment(id={self.id}, user_id={self.user_id})>"


class AssignmentSubmission(Base):
    """Assignment submission model (file storage)."""

    __tablename__ = "assignment_submission"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_assignment_id: Mapped[int] = mapped_column(
        ForeignKey("user_assignment.id", ondelete="CASCADE")
    )
    tenant_id: Mapped[int] = mapped_column(ForeignKey("tenant.id", ondelete="CASCADE"))
    file_name: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    file_type: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    file_size: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    s3_key: Mapped[Optional[str]] = mapped_column(String(500), unique=True, index=True, nullable=True)
    s3_url: Mapped[Optional[str]] = mapped_column(String(1000), nullable=True)
    submission_text: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    submitted_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    def __repr__(self) -> str:
        return f"<AssignmentSubmission(id={self.id}, user_assignment_id={self.user_assignment_id})>"


# Import User for type hints
from app.models.user import User
