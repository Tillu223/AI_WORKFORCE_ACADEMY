"""Assessment and quiz models."""

from datetime import datetime
from typing import Optional
from sqlalchemy import String, DateTime, Boolean, Text, Integer, ForeignKey, Float
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Assessment(Base):
    """Assessment model."""

    __tablename__ = "assessment"

    id: Mapped[int] = mapped_column(primary_key=True)
    lesson_id: Mapped[Optional[int]] = mapped_column(ForeignKey("lesson.id", ondelete="SET NULL"), nullable=True)
    tenant_id: Mapped[int] = mapped_column(ForeignKey("tenant.id", ondelete="CASCADE"))
    title: Mapped[str] = mapped_column(String(255), index=True)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    assessment_type: Mapped[str] = mapped_column(String(50), default="quiz")
    total_questions: Mapped[int] = mapped_column(Integer, default=0)
    passing_score: Mapped[int] = mapped_column(Integer, default=70)
    time_limit_minutes: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    is_published: Mapped[bool] = mapped_column(Boolean, default=False)
    allow_retake: Mapped[bool] = mapped_column(Boolean, default=True)
    max_retakes: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    created_by: Mapped[int] = mapped_column(ForeignKey("user.id", ondelete="SET NULL"), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow
    )

    questions: Mapped[list["AssessmentQuestion"]] = relationship("AssessmentQuestion", back_populates="assessment")
    user_assessments: Mapped[list["UserAssessment"]] = relationship("UserAssessment", back_populates="assessment")

    def __repr__(self) -> str:
        return f"<Assessment(id={self.id}, title={self.title})>"


class AssessmentQuestion(Base):
    """Assessment question model."""

    __tablename__ = "assessment_question"

    id: Mapped[int] = mapped_column(primary_key=True)
    assessment_id: Mapped[int] = mapped_column(ForeignKey("assessment.id", ondelete="CASCADE"))
    tenant_id: Mapped[int] = mapped_column(ForeignKey("tenant.id", ondelete="CASCADE"))
    question_text: Mapped[str] = mapped_column(Text)
    question_type: Mapped[str] = mapped_column(String(50))
    options: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    correct_answer: Mapped[str] = mapped_column(Text)
    explanation: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    points: Mapped[int] = mapped_column(Integer, default=1)
    order: Mapped[int] = mapped_column(Integer, default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow
    )

    assessment: Mapped["Assessment"] = relationship("Assessment", back_populates="questions")

    def __repr__(self) -> str:
        return f"<AssessmentQuestion(id={self.id}, assessment_id={self.assessment_id})>"


class UserAssessment(Base):
    """User assessment attempt model."""

    __tablename__ = "user_assessment"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("user.id", ondelete="CASCADE"))
    assessment_id: Mapped[int] = mapped_column(ForeignKey("assessment.id", ondelete="CASCADE"))
    tenant_id: Mapped[int] = mapped_column(ForeignKey("tenant.id", ondelete="CASCADE"))
    score: Mapped[int] = mapped_column(Integer)
    max_score: Mapped[int] = mapped_column(Integer)
    percentage: Mapped[float] = mapped_column(Float)
    is_passed: Mapped[bool] = mapped_column(Boolean)
    answers: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    started_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    time_taken_seconds: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)

    user: Mapped["User"] = relationship("User")
    assessment: Mapped["Assessment"] = relationship("Assessment", back_populates="user_assessments")

    def __repr__(self) -> str:
        return f"<UserAssessment(id={self.id}, user_id={self.user_id})>"


# Import User for type hints
from app.models.user import User
