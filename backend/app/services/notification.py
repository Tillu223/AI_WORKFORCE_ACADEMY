"""Notification service for business logic."""

from datetime import datetime
from typing import Optional, List, Tuple
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.notification import (
    Notification,
    NotificationPreference,
    NotificationType,
    NotificationPriority,
)
from app.repositories.notification import (
    NotificationRepository,
    NotificationPreferenceRepository,
)
from app.schemas.notification import (
    NotificationCreate,
    NotificationCreateBulk,
    NotificationPreferenceUpdate,
)


class NotificationService:
    """Service for notification operations."""

    def __init__(self, session: AsyncSession):
        self.session = session
        self.repo = NotificationRepository(session)
        self.pref_repo = NotificationPreferenceRepository(session)

    async def create_notification(
        self,
        user_id: int,
        tenant_id: int,
        title: str,
        message: str,
        notification_type: NotificationType = NotificationType.SYSTEM_ANNOUNCEMENT,
        priority: NotificationPriority = NotificationPriority.MEDIUM,
        entity_type: Optional[str] = None,
        entity_id: Optional[int] = None,
        action_url: Optional[str] = None,
        expires_at: Optional[datetime] = None,
        check_preferences: bool = True,
    ) -> Optional[Notification]:
        """Create a notification for a user.

        If check_preferences is True, respects user's notification preferences.
        """
        if check_preferences:
            prefs = await self.pref_repo.get_by_user(user_id, tenant_id)
            if prefs and not prefs.inapp_enabled:
                return None

            # Check type-specific preferences
            if prefs:
                type_map = {
                    NotificationType.ASSIGNMENT_CREATED: prefs.inapp_assignments,
                    NotificationType.ASSIGNMENT_DUE: prefs.inapp_assignments,
                    NotificationType.ASSIGNMENT_GRADED: prefs.inapp_assignments,
                    NotificationType.ASSESSMENT_AVAILABLE: prefs.inapp_assessments,
                    NotificationType.ASSESSMENT_GRADED: prefs.inapp_assessments,
                    NotificationType.COURSE_ENROLLED: prefs.inapp_courses,
                    NotificationType.COURSE_COMPLETED: prefs.inapp_courses,
                    NotificationType.LEARNING_PATH_ENROLLED: prefs.inapp_courses,
                    NotificationType.LEARNING_PATH_COMPLETED: prefs.inapp_courses,
                    NotificationType.SYSTEM_ANNOUNCEMENT: prefs.inapp_system,
                }
                if notification_type in type_map and not type_map[notification_type]:
                    return None

        notification = await self.repo.create(
            user_id=user_id,
            tenant_id=tenant_id,
            title=title,
            message=message,
            notification_type=notification_type,
            priority=priority,
            entity_type=entity_type,
            entity_id=entity_id,
            action_url=action_url,
            expires_at=expires_at,
        )
        await self.session.commit()
        return notification

    async def create_bulk_notifications(
        self,
        user_ids: List[int],
        tenant_id: int,
        title: str,
        message: str,
        notification_type: NotificationType = NotificationType.SYSTEM_ANNOUNCEMENT,
        priority: NotificationPriority = NotificationPriority.MEDIUM,
        entity_type: Optional[str] = None,
        entity_id: Optional[int] = None,
        action_url: Optional[str] = None,
        expires_at: Optional[datetime] = None,
    ) -> List[Notification]:
        """Create notifications for multiple users."""
        notifications = await self.repo.create_bulk(
            user_ids=user_ids,
            tenant_id=tenant_id,
            title=title,
            message=message,
            notification_type=notification_type,
            priority=priority,
            entity_type=entity_type,
            entity_id=entity_id,
            action_url=action_url,
            expires_at=expires_at,
        )
        await self.session.commit()
        return notifications

    async def get_notification(
        self, notification_id: int, user_id: int, tenant_id: int
    ) -> Optional[Notification]:
        """Get a specific notification."""
        return await self.repo.get_by_id(notification_id, user_id, tenant_id)

    async def get_user_notifications(
        self,
        user_id: int,
        tenant_id: int,
        page: int = 1,
        page_size: int = 20,
        unread_only: bool = False,
        notification_type: Optional[NotificationType] = None,
    ) -> Tuple[List[Notification], int, int]:
        """Get paginated notifications for a user.

        Returns (notifications, total_count, unread_count)
        """
        notifications, total = await self.repo.get_user_notifications(
            user_id=user_id,
            tenant_id=tenant_id,
            page=page,
            page_size=page_size,
            unread_only=unread_only,
            notification_type=notification_type,
        )
        unread_count = await self.repo.get_unread_count(user_id, tenant_id)
        return notifications, total, unread_count

    async def mark_as_read(
        self, notification_ids: List[int], user_id: int, tenant_id: int
    ) -> int:
        """Mark notifications as read."""
        count = await self.repo.mark_as_read(notification_ids, user_id, tenant_id)
        await self.session.commit()
        return count

    async def mark_all_as_read(self, user_id: int, tenant_id: int) -> int:
        """Mark all notifications as read."""
        count = await self.repo.mark_all_as_read(user_id, tenant_id)
        await self.session.commit()
        return count

    async def delete_notification(
        self, notification_id: int, user_id: int, tenant_id: int
    ) -> bool:
        """Delete a notification."""
        deleted = await self.repo.delete_notification(
            notification_id, user_id, tenant_id
        )
        if deleted:
            await self.session.commit()
        return deleted

    async def get_summary(self, user_id: int, tenant_id: int) -> dict:
        """Get notification summary."""
        return await self.repo.get_summary(user_id, tenant_id)

    async def get_unread_count(self, user_id: int, tenant_id: int) -> int:
        """Get unread notification count."""
        return await self.repo.get_unread_count(user_id, tenant_id)

    async def cleanup_expired(self, tenant_id: int) -> int:
        """Remove expired notifications."""
        count = await self.repo.delete_expired(tenant_id)
        if count > 0:
            await self.session.commit()
        return count

    # Preference management
    async def get_preferences(
        self, user_id: int, tenant_id: int
    ) -> NotificationPreference:
        """Get user notification preferences (creates defaults if none exist)."""
        return await self.pref_repo.get_or_create(user_id, tenant_id)

    async def update_preferences(
        self,
        user_id: int,
        tenant_id: int,
        updates: NotificationPreferenceUpdate,
    ) -> Optional[NotificationPreference]:
        """Update user notification preferences."""
        # Ensure preferences exist
        await self.pref_repo.get_or_create(user_id, tenant_id)

        # Apply updates
        prefs = await self.pref_repo.update(
            user_id,
            tenant_id,
            **updates.model_dump(exclude_unset=True),
        )
        await self.session.commit()
        return prefs


# Convenience functions for creating specific notification types
async def notify_assignment_created(
    session: AsyncSession,
    user_id: int,
    tenant_id: int,
    assignment_id: int,
    assignment_title: str,
) -> Optional[Notification]:
    """Create notification for new assignment."""
    service = NotificationService(session)
    return await service.create_notification(
        user_id=user_id,
        tenant_id=tenant_id,
        title="New Assignment",
        message=f"You have been assigned: {assignment_title}",
        notification_type=NotificationType.ASSIGNMENT_CREATED,
        priority=NotificationPriority.MEDIUM,
        entity_type="assignment",
        entity_id=assignment_id,
        action_url=f"/trainee/assignments/{assignment_id}",
    )


async def notify_assignment_graded(
    session: AsyncSession,
    user_id: int,
    tenant_id: int,
    assignment_id: int,
    assignment_title: str,
    score: float,
) -> Optional[Notification]:
    """Create notification for graded assignment."""
    service = NotificationService(session)
    return await service.create_notification(
        user_id=user_id,
        tenant_id=tenant_id,
        title="Assignment Graded",
        message=f"Your assignment '{assignment_title}' has been graded. Score: {score}%",
        notification_type=NotificationType.ASSIGNMENT_GRADED,
        priority=NotificationPriority.HIGH,
        entity_type="assignment",
        entity_id=assignment_id,
        action_url=f"/trainee/assignments/{assignment_id}",
    )


async def notify_course_enrolled(
    session: AsyncSession,
    user_id: int,
    tenant_id: int,
    course_id: int,
    course_title: str,
) -> Optional[Notification]:
    """Create notification for course enrollment."""
    service = NotificationService(session)
    return await service.create_notification(
        user_id=user_id,
        tenant_id=tenant_id,
        title="Course Enrolled",
        message=f"You have been enrolled in: {course_title}",
        notification_type=NotificationType.COURSE_ENROLLED,
        priority=NotificationPriority.MEDIUM,
        entity_type="course",
        entity_id=course_id,
        action_url=f"/trainee/courses/{course_id}",
    )


async def notify_assessment_available(
    session: AsyncSession,
    user_id: int,
    tenant_id: int,
    assessment_id: int,
    assessment_title: str,
) -> Optional[Notification]:
    """Create notification for available assessment."""
    service = NotificationService(session)
    return await service.create_notification(
        user_id=user_id,
        tenant_id=tenant_id,
        title="Assessment Available",
        message=f"A new assessment is available: {assessment_title}",
        notification_type=NotificationType.ASSESSMENT_AVAILABLE,
        priority=NotificationPriority.MEDIUM,
        entity_type="assessment",
        entity_id=assessment_id,
        action_url=f"/trainee/assessments/{assessment_id}",
    )


async def notify_progress_milestone(
    session: AsyncSession,
    user_id: int,
    tenant_id: int,
    milestone: str,
    entity_type: str,
    entity_id: int,
) -> Optional[Notification]:
    """Create notification for progress milestone."""
    service = NotificationService(session)
    return await service.create_notification(
        user_id=user_id,
        tenant_id=tenant_id,
        title="Milestone Achieved!",
        message=milestone,
        notification_type=NotificationType.PROGRESS_MILESTONE,
        priority=NotificationPriority.LOW,
        entity_type=entity_type,
        entity_id=entity_id,
    )
