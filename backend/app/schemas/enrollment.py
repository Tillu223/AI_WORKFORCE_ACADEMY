"""Enrollment schemas for courses and learning paths.

Phase 7.9.1: User Enrollment Management
Security: User identity is derived from JWT token - schemas do not accept user_id from client.
"""

from datetime import datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict
from app.models.enrollment import EnrollmentStatus


class CourseEnrollmentBase(BaseModel):
    """Base course enrollment schema."""
    course_id: int


class CourseEnrollmentCreate(CourseEnrollmentBase):
    """Course enrollment creation schema.

    Note: user_id and tenant_id are NOT accepted from client.
    They are derived from the authenticated user's JWT token.
    """
    pass


class CourseEnrollmentResponse(BaseModel):
    """Course enrollment response schema."""
    id: int
    tenant_id: int
    user_id: int
    course_id: int
    status: EnrollmentStatus
    enrolled_at: datetime
    completed_at: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class CourseEnrollmentWithDetails(CourseEnrollmentResponse):
    """Course enrollment with course details."""
    course_title: str
    course_description: Optional[str] = None
    learning_path_id: int
    learning_path_title: str


class LearningPathEnrollmentBase(BaseModel):
    """Base learning path enrollment schema."""
    learning_path_id: int


class LearningPathEnrollmentCreate(LearningPathEnrollmentBase):
    """Learning path enrollment creation schema.

    Note: user_id and tenant_id are NOT accepted from client.
    They are derived from the authenticated user's JWT token.
    """
    pass


class LearningPathEnrollmentResponse(BaseModel):
    """Learning path enrollment response schema."""
    id: int
    tenant_id: int
    user_id: int
    learning_path_id: int
    status: EnrollmentStatus
    enrolled_at: datetime
    completed_at: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class LearningPathEnrollmentWithDetails(LearningPathEnrollmentResponse):
    """Learning path enrollment with learning path details."""
    learning_path_title: str
    learning_path_description: Optional[str] = None
    difficulty_level: str
    estimated_hours: int
    course_count: int
    courses_completed: int = 0
    progress_percentage: float = 0.0


class EnrollmentStatusUpdate(BaseModel):
    """Update enrollment status."""
    status: EnrollmentStatus


class MyEnrollmentsResponse(BaseModel):
    """Response for user's enrollments."""
    learning_paths: list[LearningPathEnrollmentWithDetails]
    courses: list[CourseEnrollmentWithDetails]
