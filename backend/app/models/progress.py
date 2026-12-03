"""Progress tracking models.

Phase 7.9.4: Course Progress Tracking
Tracks user progress through lessons and courses.
"""

from datetime import datetime
from sqlalchemy import Column, Integer, ForeignKey, DateTime, Boolean, UniqueConstraint
from sqlalchemy.orm import relationship
from app.database import Base


class LessonProgress(Base):
    """Tracks user progress for individual lessons."""

    __tablename__ = "lesson_progress"

    id = Column(Integer, primary_key=True, index=True)
    tenant_id = Column(Integer, ForeignKey("tenant.id"), nullable=False, index=True)
    user_id = Column(Integer, ForeignKey("user.id"), nullable=False, index=True)
    lesson_id = Column(Integer, ForeignKey("lesson.id"), nullable=False, index=True)
    course_id = Column(Integer, ForeignKey("course.id"), nullable=False, index=True)

    is_completed = Column(Boolean, default=False, nullable=False)
    completed_at = Column(DateTime, nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    __table_args__ = (
        UniqueConstraint("user_id", "lesson_id", name="uq_user_lesson_progress"),
    )

    # Relationships
    tenant = relationship("Tenant", backref="lesson_progress")
    user = relationship("User", backref="lesson_progress")
    lesson = relationship("Lesson", backref="user_progress")
    course = relationship("Course", backref="lesson_progress")
