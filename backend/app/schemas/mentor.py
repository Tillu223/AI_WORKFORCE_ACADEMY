"""Mentor-related schemas."""

from datetime import datetime
from typing import Optional, Literal
from pydantic import BaseModel, ConfigDict, Field, model_validator


class TraineeListItem(BaseModel):
    """Trainee list item schema for mentor dashboard."""

    id: int
    full_name: str
    email: str
    avatar_url: Optional[str] = None
    courses_enrolled: int = 0
    courses_completed: int = 0
    assignments_pending: int = 0
    last_active_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)


class TraineeProgressResponse(BaseModel):
    """Trainee progress response schema."""

    trainee_id: int
    tenant_id: int
    full_name: str
    email: str
    courses_enrolled: int = 0
    courses_completed: int = 0
    assignments_pending: int = 0
    assignments_completed: int = 0
    assessments_taken: int = 0
    average_score: Optional[float] = None
    last_active_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)


class FeedbackCreate(BaseModel):
    """Create feedback schema."""

    trainee_id: int
    feedback_type: Literal["general", "assignment", "assessment", "progress"] = "general"
    content: str = Field(..., min_length=1, max_length=5000)
    is_private: bool = False


class FeedbackUpdate(BaseModel):
    """Update feedback schema."""

    feedback_type: Optional[Literal["general", "assignment", "assessment", "progress"]] = None
    content: Optional[str] = Field(default=None, min_length=1, max_length=5000)
    is_private: Optional[bool] = None

    @model_validator(mode="after")
    def check_at_least_one_field(self) -> "FeedbackUpdate":
        """Ensure at least one field is provided for update."""
        if self.feedback_type is None and self.content is None and self.is_private is None:
            raise ValueError("At least one field must be provided for update")
        return self


class FeedbackResponse(BaseModel):
    """Feedback response schema."""

    id: int
    mentor_id: int
    trainee_id: int
    tenant_id: int
    feedback_type: str
    content: str
    is_private: bool
    mentor_name: Optional[str] = None
    trainee_name: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
