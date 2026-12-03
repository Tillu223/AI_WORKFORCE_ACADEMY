"""Enrollment models for courses and learning paths.

Phase 7.9.1: User Enrollment Management
Security: All enrollment operations derive user_id from JWT token, never from client.
"""

from datetime import datetime
from enum import Enum
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Enum as SQLEnum, UniqueConstraint
from sqlalchemy.orm import relationship
from app.database import Base


class EnrollmentStatus(str, Enum):
    """Enrollment status values."""
    ENROLLED = "enrolled"
    COMPLETED = "completed"
    DROPPED = "dropped"


class CourseEnrollment(Base):
    """Course enrollment model.

    Tracks user enrollment in individual courses with status and timestamps.
    Tenant isolation is enforced - users can only enroll in courses within their tenant.
    """
    __tablename__ = "course_enrollment"

    id = Column(Integer, primary_key=True, index=True)
    tenant_id = Column(Integer, ForeignKey("tenant.id", ondelete="CASCADE"), nullable=False, index=True)
    user_id = Column(Integer, ForeignKey("user.id", ondelete="CASCADE"), nullable=False, index=True)
    course_id = Column(Integer, ForeignKey("course.id", ondelete="CASCADE"), nullable=False, index=True)
    status = Column(SQLEnum(EnrollmentStatus), nullable=False, default=EnrollmentStatus.ENROLLED)
    enrolled_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    completed_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at = Column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    user = relationship("User", back_populates="course_enrollments")
    course = relationship("Course", back_populates="enrollments")

    __table_args__ = (
        UniqueConstraint("user_id", "course_id", name="uq_user_course_enrollment"),
    )


class LearningPathEnrollment(Base):
    """Learning path enrollment model.

    Tracks user enrollment in learning paths with status and timestamps.
    Tenant isolation is enforced - users can only enroll in learning paths within their tenant.
    """
    __tablename__ = "learning_path_enrollment"

    id = Column(Integer, primary_key=True, index=True)
    tenant_id = Column(Integer, ForeignKey("tenant.id", ondelete="CASCADE"), nullable=False, index=True)
    user_id = Column(Integer, ForeignKey("user.id", ondelete="CASCADE"), nullable=False, index=True)
    learning_path_id = Column(Integer, ForeignKey("learning_path.id", ondelete="CASCADE"), nullable=False, index=True)
    status = Column(SQLEnum(EnrollmentStatus), nullable=False, default=EnrollmentStatus.ENROLLED)
    enrolled_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    completed_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at = Column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    user = relationship("User", back_populates="learning_path_enrollments")
    learning_path = relationship("LearningPath", back_populates="enrollments")

    __table_args__ = (
        UniqueConstraint("user_id", "learning_path_id", name="uq_user_learning_path_enrollment"),
    )
