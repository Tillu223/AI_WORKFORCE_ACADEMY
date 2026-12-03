"""Notification repository for database operations."""

from datetime import datetime
from typing import Optional, List, Tuple
from sqlalchemy import select, update, delete, func, and_
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.notification import (
    Notification,
    NotificationPreference,
    NotificationType,
    NotificationPriority,
)


class NotificationRepository:
    """Repository for notification database operations."""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def create(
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
    ) -> Notification:
        """Create a new notification."""
        notification = Notification(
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
        self.session.add(notification)
        await self.session.flush()
        return notification

    async def create_bulk(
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
        notifications = []
        for user_id in user_ids:
            notification = Notification(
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
            self.session.add(notification)
            notifications.append(notification)
        await self.session.flush()
        return notifications

    async def get_by_id(
        self, notification_id: int, user_id: int, tenant_id: int
    ) -> Optional[Notification]:
        """Get a notification by ID with ownership verification."""
        query = select(Notification).where(
            and_(
                Notification.id == notification_id,
                Notification.user_id == user_id,
                Notification.tenant_id == tenant_id,
            )
        )
        result = await self.session.execute(query)
        return result.scalar_one_or_none()

    async def get_user_notifications(
        self,
        user_id: int,
        tenant_id: int,
        page: int = 1,
        page_size: int = 20,
        unread_only: bool = False,
        notification_type: Optional[NotificationType] = None,
    ) -> Tuple[List[Notification], int]:
        """Get paginated notifications for a user."""
        conditions = [
            Notification.user_id == user_id,
            Notification.tenant_id == tenant_id,
        ]

        if unread_only:
            conditions.append(Notification.is_read == False)

        if notification_type:
            conditions.append(Notification.notification_type == notification_type)

        # Count total
        count_query = select(func.count(Notification.id)).where(and_(*conditions))
        total_result = await self.session.execute(count_query)
        total = total_result.scalar() or 0

        # Get paginated results
        offset = (page - 1) * page_size
        query = (
            select(Notification)
            .where(and_(*conditions))
            .order_by(Notification.created_at.desc())
            .offset(offset)
            .limit(page_size)
        )
        result = await self.session.execute(query)
        notifications = list(result.scalars().all())

        return notifications, total

    async def get_unread_count(self, user_id: int, tenant_id: int) -> int:
        """Get count of unread notifications."""
        query = select(func.count(Notification.id)).where(
            and_(
                Notification.user_id == user_id,
                Notification.tenant_id == tenant_id,
                Notification.is_read == False,
            )
        )
        result = await self.session.execute(query)
        return result.scalar() or 0

    async def mark_as_read(
        self, notification_ids: List[int], user_id: int, tenant_id: int
    ) -> int:
        """Mark specific notifications as read."""
        query = (
            update(Notification)
            .where(
                and_(
                    Notification.id.in_(notification_ids),
                    Notification.user_id == user_id,
                    Notification.tenant_id == tenant_id,
                    Notification.is_read == False,
                )
            )
            .values(is_read=True, read_at=datetime.utcnow())
        )
        result = await self.session.execute(query)
        return result.rowcount

    async def mark_all_as_read(self, user_id: int, tenant_id: int) -> int:
        """Mark all notifications as read for a user."""
        query = (
            update(Notification)
            .where(
                and_(
                    Notification.user_id == user_id,
                    Notification.tenant_id == tenant_id,
                    Notification.is_read == False,
                )
            )
            .values(is_read=True, read_at=datetime.utcnow())
        )
        result = await self.session.execute(query)
        return result.rowcount

    async def delete_notification(
        self, notification_id: int, user_id: int, tenant_id: int
    ) -> bool:
        """Delete a notification."""
        query = delete(Notification).where(
            and_(
                Notification.id == notification_id,
                Notification.user_id == user_id,
                Notification.tenant_id == tenant_id,
            )
        )
        result = await self.session.execute(query)
        return result.rowcount > 0

    async def delete_expired(self, tenant_id: int) -> int:
        """Delete expired notifications for a tenant."""
        query = delete(Notification).where(
            and_(
                Notification.tenant_id == tenant_id,
                Notification.expires_at.isnot(None),
                Notification.expires_at < datetime.utcnow(),
            )
        )
        result = await self.session.execute(query)
        return result.rowcount

    async def get_summary(
        self, user_id: int, tenant_id: int
    ) -> dict:
        """Get notification summary for a user."""
        # Total count
        total_query = select(func.count(Notification.id)).where(
            and_(
                Notification.user_id == user_id,
                Notification.tenant_id == tenant_id,
            )
        )
        total_result = await self.session.execute(total_query)
        total = total_result.scalar() or 0

        # Unread count
        unread = await self.get_unread_count(user_id, tenant_id)

        # By type
        type_query = (
            select(Notification.notification_type, func.count(Notification.id))
            .where(
                and_(
                    Notification.user_id == user_id,
                    Notification.tenant_id == tenant_id,
                )
            )
            .group_by(Notification.notification_type)
        )
        type_result = await self.session.execute(type_query)
        by_type = {str(row[0].value): row[1] for row in type_result.all()}

        # By priority
        priority_query = (
            select(Notification.priority, func.count(Notification.id))
            .where(
                and_(
                    Notification.user_id == user_id,
                    Notification.tenant_id == tenant_id,
                )
            )
            .group_by(Notification.priority)
        )
        priority_result = await self.session.execute(priority_query)
        by_priority = {str(row[0].value): row[1] for row in priority_result.all()}

        return {
            "total": total,
            "unread": unread,
            "by_type": by_type,
            "by_priority": by_priority,
        }


class NotificationPreferenceRepository:
    """Repository for notification preference database operations."""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_by_user(
        self, user_id: int, tenant_id: int
    ) -> Optional[NotificationPreference]:
        """Get preferences for a user."""
        query = select(NotificationPreference).where(
            and_(
                NotificationPreference.user_id == user_id,
                NotificationPreference.tenant_id == tenant_id,
            )
        )
        result = await self.session.execute(query)
        return result.scalar_one_or_none()

    async def create(
        self, user_id: int, tenant_id: int, **kwargs
    ) -> NotificationPreference:
        """Create notification preferences for a user."""
        preference = NotificationPreference(
            user_id=user_id,
            tenant_id=tenant_id,
            **kwargs,
        )
        self.session.add(preference)
        await self.session.flush()
        return preference

    async def update(
        self, user_id: int, tenant_id: int, **kwargs
    ) -> Optional[NotificationPreference]:
        """Update notification preferences for a user."""
        preference = await self.get_by_user(user_id, tenant_id)
        if not preference:
            return None

        for key, value in kwargs.items():
            if value is not None and hasattr(preference, key):
                setattr(preference, key, value)

        await self.session.flush()
        return preference

    async def get_or_create(
        self, user_id: int, tenant_id: int
    ) -> NotificationPreference:
        """Get or create default preferences for a user."""
        preference = await self.get_by_user(user_id, tenant_id)
        if not preference:
            preference = await self.create(user_id, tenant_id)
        return preference
