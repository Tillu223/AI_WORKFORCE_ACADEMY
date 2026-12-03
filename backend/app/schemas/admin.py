"""Admin-related schemas."""

from datetime import datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict


class MentorOverviewResponse(BaseModel):
    """Mentor overview response schema for admin dashboard."""

    id: int
    full_name: str
    email: str
    tenant_id: int
    avatar_url: Optional[str] = None
    assigned_trainees: int = 0
    active_trainees: int = 0
    pending_reviews: int = 0
    feedback_given_this_month: int = 0
    last_active_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)
