"""Assessment and quiz schemas."""

from datetime import datetime
from typing import Optional
from pydantic import BaseModel


class AssessmentQuestionBase(BaseModel):
    """Base question schema."""

    question_text: str
    question_type: str  # multiple_choice, true_false, short_answer, essay
    options: Optional[list[str]] = None
    correct_answer: str
    points: int


class AssessmentQuestionCreate(AssessmentQuestionBase):
    """Question creation schema."""

    assessment_id: int
    order: int


class AssessmentQuestionResponse(AssessmentQuestionBase):
    """Question response schema."""

    id: int
    assessment_id: int
    order: int
    created_at: datetime
    updated_at: datetime

    class Config:
        """Pydantic config."""

        from_attributes = True


class AssessmentBase(BaseModel):
    """Base assessment schema."""

    title: str
    description: Optional[str] = None
    passing_score: float
    total_points: int
    time_limit_minutes: Optional[int] = None


class AssessmentCreate(AssessmentBase):
    """Assessment creation schema."""

    course_id: int


class AssessmentUpdate(BaseModel):
    """Assessment update schema."""

    title: Optional[str] = None
    description: Optional[str] = None
    passing_score: Optional[float] = None
    total_points: Optional[int] = None
    time_limit_minutes: Optional[int] = None
    is_published: Optional[bool] = None


class AssessmentResponse(AssessmentBase):
    """Assessment response schema."""

    id: int
    course_id: int
    is_published: bool
    created_at: datetime
    updated_at: datetime
    questions: Optional[list[AssessmentQuestionResponse]] = None

    class Config:
        """Pydantic config."""

        from_attributes = True


class UserAssessmentBase(BaseModel):
    """Base user assessment schema."""

    user_id: int
    assessment_id: int


class UserAssessmentResponse(UserAssessmentBase):
    """User assessment response schema."""

    id: int
    score: Optional[int] = None
    max_score: Optional[int] = None
    percentage: Optional[float] = None
    is_passed: Optional[bool] = None
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None

    class Config:
        """Pydantic config."""

        from_attributes = True


class AssessmentSubmitRequest(BaseModel):
    """Request to submit assessment.

    Note: user_id is no longer accepted from the client.
    It is derived from the authenticated JWT token for security.
    """

    answers: dict  # {question_id: answer}


class AssessmentResultResponse(BaseModel):
    """Assessment result response."""

    user_id: int
    assessment_id: int
    score: float
    passed: bool
    total_points: int
    completed_at: datetime
    answers: Optional[dict] = None
