"""Tests for notification endpoints.

Phase 9D: Notification System Implementation.
All endpoints require JWT authentication and respect tenant isolation.
"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import delete
from app.database import get_session
from app.models.notification import Notification, NotificationPreference, NotificationType, NotificationPriority
from app.models.user import User, Role
from app.models.organization import Tenant, Organization
from app.main import app
from app.security import create_access_token


@pytest.fixture
def client(test_session):
    """Create test client."""
    app.dependency_overrides[get_session] = lambda: test_session
    tc = TestClient(app)
    yield tc
    app.dependency_overrides.clear()


@pytest.fixture
async def setup_data(test_session):
    """Create test data for notification tests."""
    await test_session.execute(delete(NotificationPreference))
    await test_session.execute(delete(Notification))
    await test_session.execute(delete(User))
    await test_session.execute(delete(Role))
    await test_session.execute(delete(Tenant))
    await test_session.execute(delete(Organization))
    await test_session.commit()

    org = Organization(name="Test Org", is_active=True)
    test_session.add(org)
    await test_session.flush()

    tenant = Tenant(organization_id=org.id, name="Test Tenant", slug="test-tenant", is_active=True)
    test_session.add(tenant)
    await test_session.flush()

    admin_role = Role(tenant_id=tenant.id, name="admin", is_system=True)
    trainee_role = Role(tenant_id=tenant.id, name="trainee", is_system=True)
    test_session.add_all([admin_role, trainee_role])
    await test_session.flush()

    admin = User(
        tenant_id=tenant.id,
        email="admin@test.com",
        username="admin",
        full_name="Admin User",
        password_hash="$2b$12$dummy",
        is_active=True,
        roles=[admin_role],
    )
    trainee = User(
        tenant_id=tenant.id,
        email="trainee@test.com",
        username="trainee",
        full_name="Trainee User",
        password_hash="$2b$12$dummy",
        is_active=True,
        roles=[trainee_role],
    )
    test_session.add_all([admin, trainee])
    await test_session.flush()

    # Create some test notifications
    notification1 = Notification(
        user_id=trainee.id,
        tenant_id=tenant.id,
        title="Test Notification 1",
        message="This is a test notification",
        notification_type=NotificationType.SYSTEM_ANNOUNCEMENT,
        priority=NotificationPriority.MEDIUM,
        is_read=False,
    )
    notification2 = Notification(
        user_id=trainee.id,
        tenant_id=tenant.id,
        title="Test Notification 2",
        message="Another test notification",
        notification_type=NotificationType.ASSIGNMENT_CREATED,
        priority=NotificationPriority.HIGH,
        is_read=True,
    )
    test_session.add_all([notification1, notification2])
    await test_session.commit()

    yield {
        "tenant": tenant,
        "admin": admin,
        "trainee": trainee,
        "notification1": notification1,
        "notification2": notification2,
    }

    await test_session.execute(delete(NotificationPreference))
    await test_session.execute(delete(Notification))
    await test_session.execute(delete(User))
    await test_session.execute(delete(Role))
    await test_session.execute(delete(Tenant))
    await test_session.execute(delete(Organization))
    await test_session.commit()


def get_token(user_id: int, email: str) -> str:
    """Generate JWT token."""
    return create_access_token({"sub": str(user_id), "email": email})


# Basic notification tests
@pytest.mark.asyncio
async def test_get_notifications(client, setup_data):
    """Test getting notifications with authentication."""
    data = setup_data
    token = get_token(data["trainee"].id, data["trainee"].email)
    headers = {"Authorization": f"Bearer {token}"}

    response = client.get("/api/v1/notifications", headers=headers)
    assert response.status_code == 200
    result = response.json()
    assert "notifications" in result
    assert "total" in result
    assert "unread_count" in result
    assert result["total"] == 2


@pytest.mark.asyncio
async def test_get_notifications_unauthenticated(client, setup_data):
    """Test getting notifications without authentication fails."""
    response = client.get("/api/v1/notifications")
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_get_notifications_pagination(client, setup_data):
    """Test notification pagination."""
    data = setup_data
    token = get_token(data["trainee"].id, data["trainee"].email)
    headers = {"Authorization": f"Bearer {token}"}

    response = client.get("/api/v1/notifications?page=1&page_size=1", headers=headers)
    assert response.status_code == 200
    result = response.json()
    assert result["page"] == 1
    assert result["page_size"] == 1
    assert len(result["notifications"]) == 1


@pytest.mark.asyncio
async def test_get_notifications_unread_only(client, setup_data):
    """Test filtering unread notifications."""
    data = setup_data
    token = get_token(data["trainee"].id, data["trainee"].email)
    headers = {"Authorization": f"Bearer {token}"}

    response = client.get("/api/v1/notifications?unread_only=true", headers=headers)
    assert response.status_code == 200
    result = response.json()
    assert result["total"] == 1  # Only 1 unread


@pytest.mark.asyncio
async def test_get_notification_summary(client, setup_data):
    """Test getting notification summary."""
    data = setup_data
    token = get_token(data["trainee"].id, data["trainee"].email)
    headers = {"Authorization": f"Bearer {token}"}

    response = client.get("/api/v1/notifications/summary", headers=headers)
    assert response.status_code == 200
    result = response.json()
    assert "total" in result
    assert "unread" in result
    assert "by_type" in result
    assert "by_priority" in result


@pytest.mark.asyncio
async def test_get_unread_count(client, setup_data):
    """Test getting unread notification count."""
    data = setup_data
    token = get_token(data["trainee"].id, data["trainee"].email)
    headers = {"Authorization": f"Bearer {token}"}

    response = client.get("/api/v1/notifications/unread-count", headers=headers)
    assert response.status_code == 200
    result = response.json()
    assert result["unread_count"] == 1


@pytest.mark.asyncio
async def test_get_single_notification(client, setup_data):
    """Test getting a specific notification."""
    data = setup_data
    token = get_token(data["trainee"].id, data["trainee"].email)
    headers = {"Authorization": f"Bearer {token}"}

    response = client.get(
        f"/api/v1/notifications/{data['notification1'].id}",
        headers=headers,
    )
    assert response.status_code == 200
    result = response.json()
    assert result["title"] == "Test Notification 1"


@pytest.mark.asyncio
async def test_get_notification_not_found(client, setup_data):
    """Test getting non-existent notification."""
    data = setup_data
    token = get_token(data["trainee"].id, data["trainee"].email)
    headers = {"Authorization": f"Bearer {token}"}

    response = client.get("/api/v1/notifications/99999", headers=headers)
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_mark_notifications_as_read(client, setup_data):
    """Test marking specific notifications as read."""
    data = setup_data
    token = get_token(data["trainee"].id, data["trainee"].email)
    headers = {"Authorization": f"Bearer {token}"}

    response = client.post(
        "/api/v1/notifications/mark-read",
        headers=headers,
        json={"notification_ids": [data["notification1"].id]},
    )
    assert response.status_code == 200
    result = response.json()
    assert result["marked_count"] == 1


@pytest.mark.asyncio
async def test_mark_all_as_read(client, setup_data):
    """Test marking all notifications as read."""
    data = setup_data
    token = get_token(data["trainee"].id, data["trainee"].email)
    headers = {"Authorization": f"Bearer {token}"}

    response = client.post("/api/v1/notifications/mark-all-read", headers=headers)
    assert response.status_code == 200
    result = response.json()
    assert "marked_count" in result


@pytest.mark.asyncio
async def test_delete_notification(client, setup_data):
    """Test deleting a notification."""
    data = setup_data
    token = get_token(data["trainee"].id, data["trainee"].email)
    headers = {"Authorization": f"Bearer {token}"}

    response = client.delete(
        f"/api/v1/notifications/{data['notification1'].id}",
        headers=headers,
    )
    assert response.status_code == 204


@pytest.mark.asyncio
async def test_delete_notification_not_found(client, setup_data):
    """Test deleting non-existent notification."""
    data = setup_data
    token = get_token(data["trainee"].id, data["trainee"].email)
    headers = {"Authorization": f"Bearer {token}"}

    response = client.delete("/api/v1/notifications/99999", headers=headers)
    assert response.status_code == 404


# Preference tests
@pytest.mark.asyncio
async def test_get_preferences(client, setup_data):
    """Test getting notification preferences."""
    data = setup_data
    token = get_token(data["trainee"].id, data["trainee"].email)
    headers = {"Authorization": f"Bearer {token}"}

    response = client.get("/api/v1/notifications/preferences/me", headers=headers)
    assert response.status_code == 200
    result = response.json()
    assert "email_enabled" in result
    assert "inapp_enabled" in result


@pytest.mark.asyncio
async def test_update_preferences(client, setup_data):
    """Test updating notification preferences."""
    data = setup_data
    token = get_token(data["trainee"].id, data["trainee"].email)
    headers = {"Authorization": f"Bearer {token}"}

    # First get to create defaults
    client.get("/api/v1/notifications/preferences/me", headers=headers)

    response = client.patch(
        "/api/v1/notifications/preferences/me",
        headers=headers,
        json={"email_enabled": False, "daily_digest": True},
    )
    assert response.status_code == 200
    result = response.json()
    assert result["email_enabled"] is False
    assert result["daily_digest"] is True


# Admin broadcast tests
@pytest.mark.asyncio
async def test_broadcast_requires_admin(client, setup_data):
    """Test broadcast endpoint requires admin role."""
    data = setup_data
    token = get_token(data["trainee"].id, data["trainee"].email)
    headers = {"Authorization": f"Bearer {token}"}

    response = client.post(
        "/api/v1/notifications/broadcast",
        headers=headers,
        json={
            "user_ids": [data["admin"].id],
            "title": "Test Broadcast",
            "message": "Test message",
        },
    )
    assert response.status_code == 403


@pytest.mark.asyncio
async def test_broadcast_as_admin(client, setup_data):
    """Test broadcast notification as admin."""
    data = setup_data
    token = get_token(data["admin"].id, data["admin"].email)
    headers = {"Authorization": f"Bearer {token}"}

    response = client.post(
        "/api/v1/notifications/broadcast",
        headers=headers,
        json={
            "user_ids": [data["trainee"].id],
            "title": "Admin Broadcast",
            "message": "Important announcement",
            "notification_type": "system_announcement",
            "priority": "high",
        },
    )
    assert response.status_code == 200
    result = response.json()
    assert result["count"] == 1


# Security tests
@pytest.mark.asyncio
async def test_cannot_access_other_user_notification(client, setup_data):
    """Test user cannot access another user's notifications."""
    data = setup_data
    # Admin tries to access trainee's notification
    token = get_token(data["admin"].id, data["admin"].email)
    headers = {"Authorization": f"Bearer {token}"}

    response = client.get(
        f"/api/v1/notifications/{data['notification1'].id}",
        headers=headers,
    )
    # Should return 404 to avoid info leak
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_cannot_delete_other_user_notification(client, setup_data):
    """Test user cannot delete another user's notifications."""
    data = setup_data
    # Admin tries to delete trainee's notification
    token = get_token(data["admin"].id, data["admin"].email)
    headers = {"Authorization": f"Bearer {token}"}

    response = client.delete(
        f"/api/v1/notifications/{data['notification1'].id}",
        headers=headers,
    )
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_user_only_sees_own_notifications(client, setup_data):
    """Test user only sees their own notifications in list."""
    data = setup_data
    # Admin should see 0 notifications (all belong to trainee)
    token = get_token(data["admin"].id, data["admin"].email)
    headers = {"Authorization": f"Bearer {token}"}

    response = client.get("/api/v1/notifications", headers=headers)
    assert response.status_code == 200
    result = response.json()
    assert result["total"] == 0
