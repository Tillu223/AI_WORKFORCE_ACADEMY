"""Support request schemas."""

from datetime import datetime
from typing import Optional, Literal
from pydantic import BaseModel, ConfigDict, Field


class SupportRequestCreate(BaseModel):
    """Create support request schema."""

    subject: str = Field(..., min_length=1, max_length=255)
    content: str = Field(..., min_length=1, max_length=5000)
    priority: Literal["low", "medium", "high"] = "medium"


class SupportRequestStatusUpdate(BaseModel):
    """Update support request status schema."""

    status: Literal["open", "in_progress", "resolved", "closed"]


class SupportRequestResponse(BaseModel):
    """Support request response schema (for mentors)."""

    id: int
    trainee_id: int
    mentor_id: Optional[int] = None
    tenant_id: int
    subject: str
    content: str
    status: str
    priority: str
    trainee_name: Optional[str] = None
    mentor_name: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    resolved_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)


class SupportRequestTraineeResponse(BaseModel):
    """Support request response schema (for trainees - limited fields)."""

    id: int
    subject: str
    content: str
    status: str
    priority: str
    mentor_name: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    resolved_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)
