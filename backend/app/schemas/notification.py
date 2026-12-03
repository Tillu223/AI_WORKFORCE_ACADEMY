"""Notification schemas for API request/response validation."""

from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field
from enum import Enum


class NotificationType(str, Enum):
    """Types of notifications."""
    ASSIGNMENT_CREATED = "assignment_created"
    ASSIGNMENT_DUE = "assignment_due"
    ASSIGNMENT_GRADED = "assignment_graded"
    ASSESSMENT_AVAILABLE = "assessment_available"
    ASSESSMENT_GRADED = "assessment_graded"
    COURSE_ENROLLED = "course_enrolled"
    COURSE_COMPLETED = "course_completed"
    LEARNING_PATH_ENROLLED = "learning_path_enrolled"
    LEARNING_PATH_COMPLETED = "learning_path_completed"
    CHAT_RESPONSE = "chat_response"
    DOCUMENT_SHARED = "document_shared"
    SYSTEM_ANNOUNCEMENT = "system_announcement"
    FEEDBACK_RECEIVED = "feedback_received"
    PROGRESS_MILESTONE = "progress_milestone"


class NotificationPriority(str, Enum):
    """Priority levels for notifications."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    URGENT = "urgent"


# Base schemas
class NotificationBase(BaseModel):
    """Base notification schema."""
    title: str = Field(..., min_length=1, max_length=255)
    message: str = Field(..., min_length=1)
    notification_type: NotificationType = NotificationType.SYSTEM_ANNOUNCEMENT
    priority: NotificationPriority = NotificationPriority.MEDIUM
    entity_type: Optional[str] = Field(None, max_length=50)
    entity_id: Optional[int] = None
    action_url: Optional[str] = Field(None, max_length=500)
    expires_at: Optional[datetime] = None


class NotificationCreate(NotificationBase):
    """Schema for creating a notification."""
    user_id: int


class NotificationCreateBulk(BaseModel):
    """Schema for creating notifications for multiple users."""
    user_ids: List[int] = Field(..., min_length=1)
    title: str = Field(..., min_length=1, max_length=255)
    message: str = Field(..., min_length=1)
    notification_type: NotificationType = NotificationType.SYSTEM_ANNOUNCEMENT
    priority: NotificationPriority = NotificationPriority.MEDIUM
    entity_type: Optional[str] = None
    entity_id: Optional[int] = None
    action_url: Optional[str] = None
    expires_at: Optional[datetime] = None


class NotificationResponse(NotificationBase):
    """Schema for notification response."""
    id: int
    user_id: int
    tenant_id: int
    is_read: bool
    read_at: Optional[datetime]
    created_at: datetime

    class Config:
        from_attributes = True


class NotificationList(BaseModel):
    """Schema for paginated notification list."""
    notifications: List[NotificationResponse]
    total: int
    unread_count: int
    page: int
    page_size: int


class NotificationMarkRead(BaseModel):
    """Schema for marking notifications as read."""
    notification_ids: List[int] = Field(..., min_length=1)


class NotificationMarkAllRead(BaseModel):
    """Response after marking all as read."""
    marked_count: int


# Preference schemas
class NotificationPreferenceBase(BaseModel):
    """Base notification preference schema."""
    email_enabled: bool = True
    email_assignments: bool = True
    email_assessments: bool = True
    email_courses: bool = True
    email_system: bool = True
    inapp_enabled: bool = True
    inapp_assignments: bool = True
    inapp_assessments: bool = True
    inapp_courses: bool = True
    inapp_system: bool = True
    daily_digest: bool = False
    weekly_digest: bool = True


class NotificationPreferenceCreate(NotificationPreferenceBase):
    """Schema for creating notification preferences."""
    pass


class NotificationPreferenceUpdate(BaseModel):
    """Schema for updating notification preferences."""
    email_enabled: Optional[bool] = None
    email_assignments: Optional[bool] = None
    email_assessments: Optional[bool] = None
    email_courses: Optional[bool] = None
    email_system: Optional[bool] = None
    inapp_enabled: Optional[bool] = None
    inapp_assignments: Optional[bool] = None
    inapp_assessments: Optional[bool] = None
    inapp_courses: Optional[bool] = None
    inapp_system: Optional[bool] = None
    daily_digest: Optional[bool] = None
    weekly_digest: Optional[bool] = None


class NotificationPreferenceResponse(NotificationPreferenceBase):
    """Schema for notification preference response."""
    id: int
    user_id: int
    tenant_id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# Summary schemas
class NotificationSummary(BaseModel):
    """Summary of notification counts."""
    total: int
    unread: int
    by_type: dict[str, int]
    by_priority: dict[str, int]
