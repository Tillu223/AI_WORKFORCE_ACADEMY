"""Organization and tenant schemas."""

from datetime import datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict


class TenantResponse(BaseModel):
    """Tenant response schema."""

    id: int
    name: str
    slug: str
    organization_id: int
    is_active: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class TenantStatsResponse(BaseModel):
    """Tenant statistics response schema."""

    tenant_id: int
    total_users: int = 0
    active_users: int = 0
    total_courses: int = 0
    total_learning_paths: int = 0
    total_documents: int = 0

    model_config = ConfigDict(from_attributes=True)
