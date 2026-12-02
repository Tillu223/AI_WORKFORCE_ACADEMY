"""Assignment schemas."""

from datetime import datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict


class AssignmentBase(BaseModel):
    """Base assignment schema."""

    title: str
    description: Optional[str] = None
    course_id: int
    due_date: Optional[datetime] = None
    max_points: int = 100
    grading_rubric: Optional[str] = None
    allow_late_submission: bool = True
    late_penalty_percent: int = 0


class AssignmentCreate(AssignmentBase):
    """Create assignment schema."""

    pass


class AssignmentUpdate(BaseModel):
    """Update assignment schema."""

    title: Optional[str] = None
    description: Optional[str] = None
    due_date: Optional[datetime] = None
    max_points: Optional[int] = None
    grading_rubric: Optional[str] = None
    allow_late_submission: Optional[bool] = None
    late_penalty_percent: Optional[int] = None
    is_published: Optional[bool] = None


class AssignmentResponse(AssignmentBase):
    """Assignment response schema."""

    id: int
    is_published: bool
    created_by: Optional[int]
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class UserAssignmentBase(BaseModel):
    """Base user assignment schema."""

    user_id: int
    assignment_id: int


class UserAssignmentCreate(UserAssignmentBase):
    """Create user assignment schema."""

    pass


class UserAssignmentResponse(UserAssignmentBase):
    """User assignment response schema."""

    id: int
    status: str
    submitted_at: Optional[datetime] = None
    score: Optional[float] = None
    feedback: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class SubmissionBase(BaseModel):
    """Base submission schema."""

    user_id: int
    assignment_id: int
    submission_text: str
    submission_file_url: Optional[str] = None


class SubmissionCreate(SubmissionBase):
    """Create submission schema."""

    pass


class SubmissionResponse(SubmissionBase):
    """Submission response schema."""

    id: int
    is_graded: bool
    score: Optional[float] = None
    max_points: int
    feedback: Optional[str] = None
    submitted_at: datetime
    graded_at: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class SubmissionGradeRequest(BaseModel):
    """Grade submission request schema."""

    score: float
    feedback: Optional[str] = None


class AssignmentStatsResponse(BaseModel):
    """Assignment statistics schema."""

    assignment_id: int
    total_submissions: int
    graded_submissions: int
    average_score: float
    highest_score: float
    lowest_score: float
