"""Notification models for in-app notifications."""

from datetime import datetime
from typing import Optional
from sqlalchemy import String, DateTime, Boolean, Text, Integer, ForeignKey, Enum
from sqlalchemy.orm import Mapped, mapped_column, relationship
import enum

from app.database import Base


class NotificationType(str, enum.Enum):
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


class NotificationPriority(str, enum.Enum):
    """Priority levels for notifications."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    URGENT = "urgent"


class Notification(Base):
    """Notification model for user notifications."""

    __tablename__ = "notification"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("user.id", ondelete="CASCADE"),
        index=True
    )
    tenant_id: Mapped[int] = mapped_column(
        ForeignKey("tenant.id", ondelete="CASCADE"),
        index=True
    )

    # Notification content
    title: Mapped[str] = mapped_column(String(255))
    message: Mapped[str] = mapped_column(Text)
    notification_type: Mapped[NotificationType] = mapped_column(
        Enum(NotificationType),
        default=NotificationType.SYSTEM_ANNOUNCEMENT
    )
    priority: Mapped[NotificationPriority] = mapped_column(
        Enum(NotificationPriority),
        default=NotificationPriority.MEDIUM
    )

    # Optional link to related entity
    entity_type: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    entity_id: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)

    # Action URL for frontend navigation
    action_url: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)

    # Status
    is_read: Mapped[bool] = mapped_column(Boolean, default=False, index=True)
    read_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, index=True
    )
    expires_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)

    # Relationships
    user: Mapped["User"] = relationship("User", back_populates="notifications")

    def __repr__(self) -> str:
        return f"<Notification(id={self.id}, user_id={self.user_id}, type={self.notification_type})>"

    def mark_as_read(self) -> None:
        """Mark notification as read."""
        self.is_read = True
        self.read_at = datetime.utcnow()


class NotificationPreference(Base):
    """User preferences for notification delivery."""

    __tablename__ = "notification_preference"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("user.id", ondelete="CASCADE"),
        unique=True,
        index=True
    )
    tenant_id: Mapped[int] = mapped_column(
        ForeignKey("tenant.id", ondelete="CASCADE"),
        index=True
    )

    # Email preferences
    email_enabled: Mapped[bool] = mapped_column(Boolean, default=True)
    email_assignments: Mapped[bool] = mapped_column(Boolean, default=True)
    email_assessments: Mapped[bool] = mapped_column(Boolean, default=True)
    email_courses: Mapped[bool] = mapped_column(Boolean, default=True)
    email_system: Mapped[bool] = mapped_column(Boolean, default=True)

    # In-app preferences
    inapp_enabled: Mapped[bool] = mapped_column(Boolean, default=True)
    inapp_assignments: Mapped[bool] = mapped_column(Boolean, default=True)
    inapp_assessments: Mapped[bool] = mapped_column(Boolean, default=True)
    inapp_courses: Mapped[bool] = mapped_column(Boolean, default=True)
    inapp_system: Mapped[bool] = mapped_column(Boolean, default=True)

    # Digest preferences
    daily_digest: Mapped[bool] = mapped_column(Boolean, default=False)
    weekly_digest: Mapped[bool] = mapped_column(Boolean, default=True)

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow
    )

    def __repr__(self) -> str:
        return f"<NotificationPreference(id={self.id}, user_id={self.user_id})>"


# Import to avoid circular imports
from app.models.user import User
