"""Tests for assignment endpoints."""

import pytest
from datetime import datetime
from fastapi.testclient import TestClient
from sqlalchemy import delete
from app.database import get_session
from app.models.assignment import Assignment, UserAssignment
from app.models.user import User, Role
from app.models.organization import Tenant
from app.models.learning import LearningPath, Course, Module, Lesson
from app.main import app
from app.security import create_access_token


@pytest.fixture
def client(test_session):
    """Create test client."""
    app.dependency_overrides[get_session] = lambda: test_session
    tc = TestClient(app)
    yield tc
    # Clean up dependency overrides
    app.dependency_overrides.clear()


@pytest.fixture
async def setup_users(test_session):
    """Create test users with roles."""
    # First clean up any leftover data
    await test_session.execute(delete(UserAssignment))
    await test_session.execute(delete(Assignment))
    await test_session.execute(delete(Lesson))
    await test_session.execute(delete(Module))
    await test_session.execute(delete(Course))
    await test_session.execute(delete(LearningPath))
    await test_session.execute(delete(User))
    await test_session.execute(delete(Role))
    await test_session.execute(delete(Tenant))
    await test_session.commit()

    # Recreate tenant for this test
    tenant = Tenant(organization_id=1, name="Test Tenant", slug="test-tenant", is_active=True)
    test_session.add(tenant)
    await test_session.flush()

    instructor_role = Role(tenant_id=tenant.id, name="instructor", is_system=True)
    student_role = Role(tenant_id=tenant.id, name="student", is_system=True)
    test_session.add(instructor_role)
    test_session.add(student_role)
    await test_session.flush()

    instructor_user = User(
        tenant_id=tenant.id,
        email="instructor@test.com",
        username="instructor",
        full_name="Instructor",
        password_hash="$2b$12$dummy",
        is_active=True,
        roles=[instructor_role],
    )

    student_user = User(
        tenant_id=tenant.id,
        email="student@test.com",
        username="student",
        full_name="Student",
        password_hash="$2b$12$dummy",
        is_active=True,
        roles=[student_role],
    )

    test_session.add_all([instructor_user, student_user])
    await test_session.flush()

    # Create learning path hierarchy for assignments
    learning_path = LearningPath(
        tenant_id=tenant.id,
        title="Test Path",
        created_by=instructor_user.id,
    )
    test_session.add(learning_path)
    await test_session.flush()

    course = Course(
        learning_path_id=learning_path.id,
        tenant_id=tenant.id,
        title="Test Course",
        created_by=instructor_user.id,
    )
    test_session.add(course)
    await test_session.flush()

    module = Module(
        course_id=course.id,
        tenant_id=tenant.id,
        title="Test Module",
        created_by=instructor_user.id,
    )
    test_session.add(module)
    await test_session.flush()

    lesson = Lesson(
        module_id=module.id,
        tenant_id=tenant.id,
        title="Test Lesson",
        content="Test content",
        created_by=instructor_user.id,
    )
    test_session.add(lesson)
    await test_session.commit()

    yield {"instructor": instructor_user, "student": student_user, "lesson": lesson}

    # Cleanup after test
    await test_session.execute(delete(UserAssignment))
    await test_session.execute(delete(Assignment))
    await test_session.execute(delete(Lesson))
    await test_session.execute(delete(Module))
    await test_session.execute(delete(Course))
    await test_session.execute(delete(LearningPath))
    await test_session.execute(delete(User))
    await test_session.execute(delete(Role))
    await test_session.execute(delete(Tenant))
    await test_session.commit()


@pytest.fixture
async def setup_lesson(test_session):
    """Create a lesson for endpoint tests that use client fixture directly."""
    # Clean up and recreate hierarchy
    await test_session.execute(delete(Lesson))
    await test_session.execute(delete(Module))
    await test_session.execute(delete(Course))
    await test_session.execute(delete(LearningPath))
    await test_session.commit()

    # Reuse the tenant and user from test_session (created in conftest)
    org_id = 1
    tenant_id = 1
    user_id = 1  # default_user created in conftest

    learning_path = LearningPath(
        tenant_id=tenant_id,
        title="Test Path",
        created_by=user_id,
    )
    test_session.add(learning_path)
    await test_session.flush()

    course = Course(
        learning_path_id=learning_path.id,
        tenant_id=tenant_id,
        title="Test Course",
        created_by=user_id,
    )
    test_session.add(course)
    await test_session.flush()

    module = Module(
        course_id=course.id,
        tenant_id=tenant_id,
        title="Test Module",
        created_by=user_id,
    )
    test_session.add(module)
    await test_session.flush()

    lesson = Lesson(
        module_id=module.id,
        tenant_id=tenant_id,
        title="Test Lesson",
        content="Test content",
        created_by=user_id,
    )
    test_session.add(lesson)
    await test_session.commit()

    yield lesson

    # Cleanup
    await test_session.execute(delete(Lesson))
    await test_session.execute(delete(Module))
    await test_session.execute(delete(Course))
    await test_session.execute(delete(LearningPath))
    await test_session.commit()


def get_token(user_id: int, email: str) -> str:
    """Generate JWT token."""
    return create_access_token({"sub": str(user_id), "email": email})


def test_list_assignments(client):
    """Test listing assignments."""
    response = client.get("/api/v1/assignments?tenant_id=1")
    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_create_assignment(client, setup_lesson):
    """Test creating assignment."""
    payload = {
        "title": "New Assignment",
        "description": "Test",
        "lesson_id": setup_lesson.id,
        "max_score": 100,
    }
    response = client.post(
        "/api/v1/assignments?tenant_id=1&created_by=1", json=payload
    )
    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "New Assignment"
    assert data["tenant_id"] == 1


def test_get_assignment(client, setup_lesson):
    """Test getting assignment."""
    # Create first
    create_payload = {
        "title": "Assignment",
        "description": "Test",
        "lesson_id": setup_lesson.id,
        "max_score": 100,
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


def test_update_assignment(client, setup_lesson):
    """Test updating assignment."""
    # Create
    create_payload = {
        "title": "Original",
        "description": "Test",
        "lesson_id": setup_lesson.id,
        "max_score": 100,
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


def test_publish_assignment(client, setup_lesson):
    """Test publishing assignment."""
    # Create
    create_payload = {
        "title": "Assignment",
        "description": "Test",
        "lesson_id": setup_lesson.id,
        "max_score": 100,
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


def test_delete_assignment(client, setup_lesson):
    """Test deleting assignment."""
    # Create
    create_payload = {
        "title": "Assignment",
        "description": "Test",
        "lesson_id": setup_lesson.id,
        "max_score": 100,
    }
    create_response = client.post(
        "/api/v1/assignments?tenant_id=1&created_by=1", json=create_payload
    )
    assignment_id = create_response.json()["id"]

    # Delete
    response = client.delete(f"/api/v1/assignments/{assignment_id}")
    assert response.status_code == 200


@pytest.mark.asyncio
async def test_submit_assignment(client, setup_users):
    """Test submitting assignment."""
    users = setup_users

    # Create assignment
    create_payload = {
        "title": "Assignment",
        "description": "Test",
        "lesson_id": users["lesson"].id,
        "max_score": 100,
    }
    create_response = client.post(
        "/api/v1/assignments?tenant_id=1&created_by=1", json=create_payload
    )
    assignment_id = create_response.json()["id"]

    # Assign to user
    instructor_token = get_token(users["instructor"].id, users["instructor"].email)
    instructor_headers = {"Authorization": f"Bearer {instructor_token}"}
    assign_response = client.post(
        f"/api/v1/assignments/{assignment_id}/assign?target_user_id={users['student'].id}",
        headers=instructor_headers,
    )
    assert assign_response.status_code == 200

    # Submit
    student_token = get_token(users["student"].id, users["student"].email)
    student_headers = {"Authorization": f"Bearer {student_token}"}
    submit_payload = {
        "user_id": users["student"].id,
        "assignment_id": assignment_id,
        "submission_text": "My answer",
    }
    response = client.post(
        f"/api/v1/assignments/{assignment_id}/submit",
        json=submit_payload,
        headers=student_headers,
    )
    assert response.status_code == 200
    data = response.json()
    assert data["is_submitted"] == True


def test_get_submissions(client):
    """Test getting submissions."""
    response = client.get("/api/v1/assignments/1/submissions?tenant_id=1")
    assert response.status_code == 200
    assert isinstance(response.json(), list)


@pytest.mark.asyncio
async def test_grade_submission(client, setup_users):
    """Test grading submission."""
    users = setup_users

    # Create assignment
    create_payload = {
        "title": "Assignment",
        "description": "Test",
        "lesson_id": users["lesson"].id,
        "max_score": 100,
    }
    create_response = client.post(
        "/api/v1/assignments?tenant_id=1&created_by=1", json=create_payload
    )
    assignment_id = create_response.json()["id"]

    # Assign to user
    instructor_token = get_token(users["instructor"].id, users["instructor"].email)
    instructor_headers = {"Authorization": f"Bearer {instructor_token}"}
    assign_response = client.post(
        f"/api/v1/assignments/{assignment_id}/assign?target_user_id={users['student'].id}",
        headers=instructor_headers,
    )
    assert assign_response.status_code == 200

    # Grade
    grade_payload = {"score": 85, "feedback": "Good work"}
    response = client.post(
        f"/api/v1/assignments/{assignment_id}/grade/{users['student'].id}",
        json=grade_payload,
        headers=instructor_headers,
    )
    assert response.status_code == 200


def test_get_stats(client):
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
