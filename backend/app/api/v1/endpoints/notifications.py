"""Notification API endpoints."""

from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_session
from app.api.v1.endpoints.users import get_current_user
from app.models.user import User
from app.models.notification import NotificationType, NotificationPriority
from app.services.notification import NotificationService
from app.schemas.notification import (
    NotificationResponse,
    NotificationList,
    NotificationMarkRead,
    NotificationMarkAllRead,
    NotificationCreateBulk,
    NotificationPreferenceResponse,
    NotificationPreferenceUpdate,
    NotificationSummary,
)

router = APIRouter(prefix="/notifications", tags=["notifications"])


def require_admin(current_user: User = Depends(get_current_user)) -> User:
    """Require admin or HR role for certain operations."""
    has_admin = any(role.name in ("admin", "hr") for role in current_user.roles)
    if not has_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin or HR role required",
        )
    return current_user


@router.get("", response_model=NotificationList)
async def get_notifications(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    unread_only: bool = Query(False),
    notification_type: Optional[str] = Query(None),
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user),
):
    """Get paginated notifications for the current user.

    - **page**: Page number (default 1)
    - **page_size**: Number of items per page (default 20, max 100)
    - **unread_only**: Only return unread notifications
    - **notification_type**: Filter by notification type
    """
    service = NotificationService(session)

    # Parse notification type if provided
    parsed_type = None
    if notification_type:
        try:
            parsed_type = NotificationType(notification_type)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid notification type: {notification_type}",
            )

    notifications, total, unread_count = await service.get_user_notifications(
        user_id=current_user.id,
        tenant_id=current_user.tenant_id,
        page=page,
        page_size=page_size,
        unread_only=unread_only,
        notification_type=parsed_type,
    )

    return NotificationList(
        notifications=[NotificationResponse.model_validate(n) for n in notifications],
        total=total,
        unread_count=unread_count,
        page=page,
        page_size=page_size,
    )


@router.get("/summary", response_model=NotificationSummary)
async def get_notification_summary(
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user),
):
    """Get notification summary for the current user."""
    service = NotificationService(session)
    summary = await service.get_summary(
        user_id=current_user.id,
        tenant_id=current_user.tenant_id,
    )
    return NotificationSummary(**summary)


@router.get("/unread-count")
async def get_unread_count(
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user),
):
    """Get unread notification count for the current user."""
    service = NotificationService(session)
    count = await service.get_unread_count(
        user_id=current_user.id,
        tenant_id=current_user.tenant_id,
    )
    return {"unread_count": count}


@router.get("/{notification_id}", response_model=NotificationResponse)
async def get_notification(
    notification_id: int,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user),
):
    """Get a specific notification by ID."""
    service = NotificationService(session)
    notification = await service.get_notification(
        notification_id=notification_id,
        user_id=current_user.id,
        tenant_id=current_user.tenant_id,
    )

    if not notification:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Notification not found",
        )

    return NotificationResponse.model_validate(notification)


@router.post("/mark-read", response_model=NotificationMarkAllRead)
async def mark_notifications_read(
    data: NotificationMarkRead,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user),
):
    """Mark specific notifications as read."""
    service = NotificationService(session)
    count = await service.mark_as_read(
        notification_ids=data.notification_ids,
        user_id=current_user.id,
        tenant_id=current_user.tenant_id,
    )
    return NotificationMarkAllRead(marked_count=count)


@router.post("/mark-all-read", response_model=NotificationMarkAllRead)
async def mark_all_notifications_read(
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user),
):
    """Mark all notifications as read for the current user."""
    service = NotificationService(session)
    count = await service.mark_all_as_read(
        user_id=current_user.id,
        tenant_id=current_user.tenant_id,
    )
    return NotificationMarkAllRead(marked_count=count)


@router.delete("/{notification_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_notification(
    notification_id: int,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user),
):
    """Delete a specific notification."""
    service = NotificationService(session)
    deleted = await service.delete_notification(
        notification_id=notification_id,
        user_id=current_user.id,
        tenant_id=current_user.tenant_id,
    )

    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Notification not found",
        )


# Admin endpoints for bulk notifications
@router.post("/broadcast", response_model=dict, dependencies=[Depends(require_admin)])
async def broadcast_notification(
    data: NotificationCreateBulk,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(require_admin),
):
    """Broadcast a notification to multiple users (admin only).

    All target users must be in the same tenant as the admin.
    """
    service = NotificationService(session)

    # Convert string enums to model enums
    notification_type = NotificationType(data.notification_type.value)
    priority = NotificationPriority(data.priority.value)

    notifications = await service.create_bulk_notifications(
        user_ids=data.user_ids,
        tenant_id=current_user.tenant_id,
        title=data.title,
        message=data.message,
        notification_type=notification_type,
        priority=priority,
        entity_type=data.entity_type,
        entity_id=data.entity_id,
        action_url=data.action_url,
        expires_at=data.expires_at,
    )

    return {
        "message": f"Notifications sent to {len(notifications)} users",
        "count": len(notifications),
    }


# Preference endpoints
@router.get("/preferences/me", response_model=NotificationPreferenceResponse)
async def get_my_preferences(
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user),
):
    """Get notification preferences for the current user."""
    service = NotificationService(session)
    prefs = await service.get_preferences(
        user_id=current_user.id,
        tenant_id=current_user.tenant_id,
    )
    await session.commit()  # Commit if new preferences were created
    return NotificationPreferenceResponse.model_validate(prefs)


@router.patch("/preferences/me", response_model=NotificationPreferenceResponse)
async def update_my_preferences(
    updates: NotificationPreferenceUpdate,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user),
):
    """Update notification preferences for the current user."""
    service = NotificationService(session)
    prefs = await service.update_preferences(
        user_id=current_user.id,
        tenant_id=current_user.tenant_id,
        updates=updates,
    )

    if not prefs:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update preferences",
        )

    return NotificationPreferenceResponse.model_validate(prefs)
