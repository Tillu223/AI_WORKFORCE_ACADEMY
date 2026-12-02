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
    score: Optional[float] = None
    passed: Optional[bool] = None
    attempts: int
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        """Pydantic config."""

        from_attributes = True


class AssessmentStartRequest(BaseModel):
    """Request to start assessment."""

    user_id: int
    assessment_id: int


class AssessmentSubmitRequest(BaseModel):
    """Request to submit assessment."""

    user_id: int
    assessment_id: int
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
