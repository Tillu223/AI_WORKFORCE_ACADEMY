"""Tests for assignment endpoints."""

import pytest
from datetime import datetime
from fastapi.testclient import TestClient
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.pool import StaticPool
from app.models.base import Base
from app.models.assignment import Assignment, UserAssignment
from app.main import app
from app.core.database import get_session


@pytest.fixture
async def async_session():
    """Create in-memory database session."""
    engine = create_async_engine(
        "sqlite+aiosqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async_session_local = AsyncSession(engine, expire_on_commit=False)
    yield async_session_local
    await async_session_local.close()


@pytest.fixture
def client(async_session):
    """Create test client."""
    app.dependency_overrides[get_session] = lambda: async_session
    return TestClient(app)


def test_list_assignments(client):
    """Test listing assignments."""
    response = client.get("/api/v1/assignments?tenant_id=1")
    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_create_assignment(client, async_session):
    """Test creating assignment."""
    payload = {
        "title": "New Assignment",
        "description": "Test",
        "course_id": 1,
        "max_points": 100,
    }
    response = client.post(
        "/api/v1/assignments?tenant_id=1&created_by=1", json=payload
    )
    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "New Assignment"
    assert data["tenant_id"] == 1


def test_get_assignment(client, async_session):
    """Test getting assignment."""
    # Create first
    create_payload = {
        "title": "Assignment",
        "description": "Test",
        "course_id": 1,
        "max_points": 100,
    }
    create_response = client.post(
        "/api/v1/assignments?tenant_id=1&created_by=1", json=create_payload
    )
    assignment_id = create_response.json()["id"]

    # Get
    response = client.get(f"/api/v1/assignments/{assignment_id}")
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == assignment_id


def test_update_assignment(client, async_session):
    """Test updating assignment."""
    # Create
    create_payload = {
        "title": "Original",
        "description": "Test",
        "course_id": 1,
        "max_points": 100,
    }
    create_response = client.post(
        "/api/v1/assignments?tenant_id=1&created_by=1", json=create_payload
    )
    assignment_id = create_response.json()["id"]

    # Update
    update_payload = {"title": "Updated"}
    response = client.put(
        f"/api/v1/assignments/{assignment_id}", json=update_payload
    )
    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "Updated"


def test_publish_assignment(client, async_session):
    """Test publishing assignment."""
    # Create
    create_payload = {
        "title": "Assignment",
        "description": "Test",
        "course_id": 1,
        "max_points": 100,
    }
    create_response = client.post(
        "/api/v1/assignments?tenant_id=1&created_by=1", json=create_payload
    )
    assignment_id = create_response.json()["id"]

    # Publish
    response = client.post(f"/api/v1/assignments/{assignment_id}/publish")
    assert response.status_code == 200
    data = response.json()
    assert data["is_published"] == True


def test_delete_assignment(client, async_session):
    """Test deleting assignment."""
    # Create
    create_payload = {
        "title": "Assignment",
        "description": "Test",
        "course_id": 1,
        "max_points": 100,
    }
    create_response = client.post(
        "/api/v1/assignments?tenant_id=1&created_by=1", json=create_payload
    )
    assignment_id = create_response.json()["id"]

    # Delete
    response = client.delete(f"/api/v1/assignments/{assignment_id}")
    assert response.status_code == 200


def test_submit_assignment(client, async_session):
    """Test submitting assignment."""
    # Create assignment
    create_payload = {
        "title": "Assignment",
        "description": "Test",
        "course_id": 1,
        "max_points": 100,
    }
    create_response = client.post(
        "/api/v1/assignments?tenant_id=1&created_by=1", json=create_payload
    )
    assignment_id = create_response.json()["id"]

    # Assign to user
    assign_payload = {"user_id": 1, "assignment_id": assignment_id}

    # Submit
    submit_payload = {
        "user_id": 1,
        "assignment_id": assignment_id,
        "submission_text": "My answer",
    }
    response = client.post(
        f"/api/v1/assignments/{assignment_id}/submit?user_id=1",
        json=submit_payload,
    )
    assert response.status_code == 200
    data = response.json()
    assert data["is_submitted"] == True


def test_get_submissions(client, async_session):
    """Test getting submissions."""
    response = client.get("/api/v1/assignments/1/submissions?tenant_id=1")
    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_grade_submission(client, async_session):
    """Test grading submission."""
    # Create and setup
    create_payload = {
        "title": "Assignment",
        "description": "Test",
        "course_id": 1,
        "max_points": 100,
    }
    create_response = client.post(
        "/api/v1/assignments?tenant_id=1&created_by=1", json=create_payload
    )
    assignment_id = create_response.json()["id"]

    # Grade
    grade_payload = {"score": 85, "feedback": "Good work"}
    response = client.post(
        f"/api/v1/assignments/{assignment_id}/grade/1?grader_id=2",
        json=grade_payload,
    )
    assert response.status_code == 200


def test_get_stats(client, async_session):
    """Test getting assignment stats."""
    response = client.get("/api/v1/assignments/1/stats")
    assert response.status_code in [200, 404]  # May not exist


def test_assignment_not_found(client):
    """Test getting non-existent assignment."""
    response = client.get("/api/v1/assignments/99999")
    assert response.status_code == 404


def test_missing_tenant_id(client):
    """Test missing required tenant_id."""
    response = client.get("/api/v1/assignments")
    assert response.status_code == 422  # Validation error
