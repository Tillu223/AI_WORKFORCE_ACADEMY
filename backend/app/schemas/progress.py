"""Progress tracking schemas.

Phase 7.9.4: Course Progress Tracking
Security: User identity is derived from JWT token - schemas do not accept user_id from client.
"""

from datetime import datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict


class LessonProgressBase(BaseModel):
    """Base lesson progress schema."""
    lesson_id: int


class LessonProgressCreate(LessonProgressBase):
    """Lesson progress creation schema.

    Note: user_id, tenant_id, and course_id are NOT accepted from client.
    They are derived from the authenticated user's JWT token and the lesson.
    """
    pass


class LessonProgressResponse(BaseModel):
    """Lesson progress response schema."""
    id: int
    tenant_id: int
    user_id: int
    lesson_id: int
    course_id: int
    is_completed: bool
    completed_at: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class LessonProgressWithDetails(LessonProgressResponse):
    """Lesson progress with lesson details."""
    lesson_title: str
    lesson_content_type: str
    lesson_sequence_order: int
    module_id: int
    module_title: str


class CourseProgressResponse(BaseModel):
    """Course progress response schema."""
    course_id: int
    course_title: str
    total_lessons: int
    completed_lessons: int
    progress_percentage: float
    lesson_progress: list[LessonProgressWithDetails] = []


class ModuleProgressResponse(BaseModel):
    """Module progress response schema."""
    module_id: int
    module_title: str
    total_lessons: int
    completed_lessons: int
    progress_percentage: float


class OverallProgressResponse(BaseModel):
    """Overall progress response schema for a user."""
    total_courses_enrolled: int
    total_courses_completed: int
    total_lessons_completed: int
    courses_progress: list[CourseProgressResponse] = []


# Assignment submission history schemas (Phase 7.9.2)
class AssignmentSubmissionHistoryItem(BaseModel):
    """Assignment submission history item."""
    id: int
    user_assignment_id: int
    tenant_id: int
    file_name: Optional[str] = None
    file_type: Optional[str] = None
    file_size: Optional[int] = None
    s3_key: Optional[str] = None
    s3_url: Optional[str] = None
    submission_text: Optional[str] = None
    submitted_at: datetime
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class MyAssignmentSubmissionResponse(BaseModel):
    """User's assignment submission with grading info."""
    assignment_id: int
    assignment_title: str
    status: str
    is_submitted: bool
    is_graded: bool
    score: Optional[float] = None
    max_score: Optional[float] = None
    feedback: Optional[str] = None
    submitted_at: Optional[datetime] = None
    graded_at: Optional[datetime] = None
    submission_count: int = 0
    submissions: list[AssignmentSubmissionHistoryItem] = []


# Assessment results history schemas (Phase 7.9.3)
class AssessmentAttemptResponse(BaseModel):
    """Assessment attempt response schema."""
    id: int
    tenant_id: int
    user_id: int
    assessment_id: int
    score: int
    max_score: int
    percentage: float
    is_passed: bool
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    time_taken: Optional[int] = None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class MyAssessmentResultResponse(BaseModel):
    """User's assessment result with assessment info."""
    assessment_id: int
    assessment_title: str
    passing_score: float
    total_points: int
    attempts: list[AssessmentAttemptResponse] = []
    best_score: Optional[int] = None
    best_percentage: Optional[float] = None
    is_passed: bool = False
    total_attempts: int = 0
