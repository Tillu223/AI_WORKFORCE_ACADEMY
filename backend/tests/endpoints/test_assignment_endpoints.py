"""Tests for assignment endpoints.

Phase 9A Security Remediation: Tests updated to use JWT authentication.
All endpoints now derive user/tenant identity from JWT tokens.
"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import delete
from app.database import get_session
from app.models.assignment import Assignment, UserAssignment
from app.models.user import User, Role
from app.models.organization import Tenant, Organization
from app.models.learning import LearningPath, Course, Module, Lesson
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
    """Create test data with proper hierarchy."""
    await test_session.execute(delete(UserAssignment))
    await test_session.execute(delete(Assignment))
    await test_session.execute(delete(Lesson))
    await test_session.execute(delete(Module))
    await test_session.execute(delete(Course))
    await test_session.execute(delete(LearningPath))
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

    instructor_role = Role(tenant_id=tenant.id, name="instructor", is_system=True)
    student_role = Role(tenant_id=tenant.id, name="student", is_system=True)
    test_session.add_all([instructor_role, student_role])
    await test_session.flush()

    instructor = User(
        tenant_id=tenant.id,
        email="instructor@test.com",
        username="instructor",
        full_name="Instructor",
        password_hash="$2b$12$dummy",
        is_active=True,
        roles=[instructor_role],
    )
    student = User(
        tenant_id=tenant.id,
        email="student@test.com",
        username="student",
        full_name="Student",
        password_hash="$2b$12$dummy",
        is_active=True,
        roles=[student_role],
    )
    test_session.add_all([instructor, student])
    await test_session.flush()

    learning_path = LearningPath(
        tenant_id=tenant.id,
        title="Test Path",
        created_by=instructor.id,
    )
    test_session.add(learning_path)
    await test_session.flush()

    course = Course(
        learning_path_id=learning_path.id,
        tenant_id=tenant.id,
        title="Test Course",
        created_by=instructor.id,
    )
    test_session.add(course)
    await test_session.flush()

    module = Module(
        course_id=course.id,
        tenant_id=tenant.id,
        title="Test Module",
        created_by=instructor.id,
    )
    test_session.add(module)
    await test_session.flush()

    lesson = Lesson(
        module_id=module.id,
        tenant_id=tenant.id,
        title="Test Lesson",
        content="Test content",
        created_by=instructor.id,
    )
    test_session.add(lesson)
    await test_session.commit()

    yield {
        "tenant": tenant,
        "instructor": instructor,
        "student": student,
        "lesson": lesson,
    }

    await test_session.execute(delete(UserAssignment))
    await test_session.execute(delete(Assignment))
    await test_session.execute(delete(Lesson))
    await test_session.execute(delete(Module))
    await test_session.execute(delete(Course))
    await test_session.execute(delete(LearningPath))
    await test_session.execute(delete(User))
    await test_session.execute(delete(Role))
    await test_session.execute(delete(Tenant))
    await test_session.execute(delete(Organization))
    await test_session.commit()


def get_token(user_id: int, email: str) -> str:
    """Generate JWT token."""
    return create_access_token({"sub": str(user_id), "email": email})


@pytest.mark.asyncio
async def test_list_assignments(client, setup_data):
    """Test listing assignments with authentication."""
    data = setup_data
    token = get_token(data["instructor"].id, data["instructor"].email)
    headers = {"Authorization": f"Bearer {token}"}

    response = client.get("/api/v1/assignments", headers=headers)
    assert response.status_code == 200
    assert isinstance(response.json(), list)


@pytest.mark.asyncio
async def test_create_assignment(client, setup_data):
    """Test creating assignment with authentication."""
    data = setup_data
    token = get_token(data["instructor"].id, data["instructor"].email)
    headers = {"Authorization": f"Bearer {token}"}

    payload = {
        "title": "New Assignment",
        "description": "Test",
        "lesson_id": data["lesson"].id,
        "max_score": 100,
    }
    response = client.post("/api/v1/assignments", json=payload, headers=headers)
    assert response.status_code == 200
    result = response.json()
    assert result["title"] == "New Assignment"
    assert result["tenant_id"] == data["tenant"].id


@pytest.mark.asyncio
async def test_get_assignment(client, setup_data):
    """Test getting assignment with authentication."""
    data = setup_data
    token = get_token(data["instructor"].id, data["instructor"].email)
    headers = {"Authorization": f"Bearer {token}"}

    create_payload = {
        "title": "Assignment",
        "description": "Test",
        "lesson_id": data["lesson"].id,
        "max_score": 100,
    }
    create_response = client.post("/api/v1/assignments", json=create_payload, headers=headers)
    assignment_id = create_response.json()["id"]

    response = client.get(f"/api/v1/assignments/{assignment_id}", headers=headers)
    assert response.status_code == 200
    assert response.json()["id"] == assignment_id


@pytest.mark.asyncio
async def test_update_assignment(client, setup_data):
    """Test updating assignment with authentication."""
    data = setup_data
    token = get_token(data["instructor"].id, data["instructor"].email)
    headers = {"Authorization": f"Bearer {token}"}

    create_payload = {
        "title": "Original",
        "description": "Test",
        "lesson_id": data["lesson"].id,
        "max_score": 100,
    }
    create_response = client.post("/api/v1/assignments", json=create_payload, headers=headers)
    assignment_id = create_response.json()["id"]

    update_payload = {"title": "Updated"}
    response = client.put(f"/api/v1/assignments/{assignment_id}", json=update_payload, headers=headers)
    assert response.status_code == 200
    assert response.json()["title"] == "Updated"


@pytest.mark.asyncio
async def test_publish_assignment(client, setup_data):
    """Test publishing assignment with authentication."""
    data = setup_data
    token = get_token(data["instructor"].id, data["instructor"].email)
    headers = {"Authorization": f"Bearer {token}"}

    create_payload = {
        "title": "Assignment",
        "description": "Test",
        "lesson_id": data["lesson"].id,
        "max_score": 100,
    }
    create_response = client.post("/api/v1/assignments", json=create_payload, headers=headers)
    assignment_id = create_response.json()["id"]

    response = client.post(f"/api/v1/assignments/{assignment_id}/publish", headers=headers)
    assert response.status_code == 200
    assert response.json()["is_published"] == True


@pytest.mark.asyncio
async def test_delete_assignment(client, setup_data):
    """Test deleting assignment with authentication."""
    data = setup_data
    token = get_token(data["instructor"].id, data["instructor"].email)
    headers = {"Authorization": f"Bearer {token}"}

    create_payload = {
        "title": "Assignment",
        "description": "Test",
        "lesson_id": data["lesson"].id,
        "max_score": 100,
    }
    create_response = client.post("/api/v1/assignments", json=create_payload, headers=headers)
    assignment_id = create_response.json()["id"]

    response = client.delete(f"/api/v1/assignments/{assignment_id}", headers=headers)
    assert response.status_code == 200


@pytest.mark.asyncio
async def test_submit_assignment(client, setup_data):
    """Test submitting assignment with authentication."""
    data = setup_data
    instructor_token = get_token(data["instructor"].id, data["instructor"].email)
    instructor_headers = {"Authorization": f"Bearer {instructor_token}"}

    create_payload = {
        "title": "Assignment",
        "description": "Test",
        "lesson_id": data["lesson"].id,
        "max_score": 100,
    }
    create_response = client.post("/api/v1/assignments", json=create_payload, headers=instructor_headers)
    assignment_id = create_response.json()["id"]

    assign_response = client.post(
        f"/api/v1/assignments/{assignment_id}/assign?target_user_id={data['student'].id}",
        headers=instructor_headers,
    )
    assert assign_response.status_code == 200

    student_token = get_token(data["student"].id, data["student"].email)
    student_headers = {"Authorization": f"Bearer {student_token}"}
    submit_payload = {"submission_text": "My answer"}
    response = client.post(
        f"/api/v1/assignments/{assignment_id}/submit",
        json=submit_payload,
        headers=student_headers,
    )
    assert response.status_code == 200
    assert response.json()["is_submitted"] == True


@pytest.mark.asyncio
async def test_get_submissions(client, setup_data):
    """Test getting submissions with authentication."""
    data = setup_data
    token = get_token(data["instructor"].id, data["instructor"].email)
    headers = {"Authorization": f"Bearer {token}"}

    create_payload = {
        "title": "Assignment",
        "description": "Test",
        "lesson_id": data["lesson"].id,
        "max_score": 100,
    }
    create_response = client.post("/api/v1/assignments", json=create_payload, headers=headers)
    assignment_id = create_response.json()["id"]

    response = client.get(f"/api/v1/assignments/{assignment_id}/submissions", headers=headers)
    assert response.status_code == 200
    assert isinstance(response.json(), list)


@pytest.mark.asyncio
async def test_grade_submission(client, setup_data):
    """Test grading submission with authentication."""
    data = setup_data
    instructor_token = get_token(data["instructor"].id, data["instructor"].email)
    instructor_headers = {"Authorization": f"Bearer {instructor_token}"}

    create_payload = {
        "title": "Assignment",
        "description": "Test",
        "lesson_id": data["lesson"].id,
        "max_score": 100,
    }
    create_response = client.post("/api/v1/assignments", json=create_payload, headers=instructor_headers)
    assignment_id = create_response.json()["id"]

    assign_response = client.post(
        f"/api/v1/assignments/{assignment_id}/assign?target_user_id={data['student'].id}",
        headers=instructor_headers,
    )
    assert assign_response.status_code == 200

    grade_payload = {"score": 85, "feedback": "Good work"}
    response = client.post(
        f"/api/v1/assignments/{assignment_id}/grade/{data['student'].id}",
        json=grade_payload,
        headers=instructor_headers,
    )
    assert response.status_code == 200


@pytest.mark.asyncio
async def test_get_stats(client, setup_data):
    """Test getting assignment stats with authentication."""
    data = setup_data
    token = get_token(data["instructor"].id, data["instructor"].email)
    headers = {"Authorization": f"Bearer {token}"}

    create_payload = {
        "title": "Assignment",
        "description": "Test",
        "lesson_id": data["lesson"].id,
        "max_score": 100,
    }
    create_response = client.post("/api/v1/assignments", json=create_payload, headers=headers)
    assignment_id = create_response.json()["id"]

    response = client.get(f"/api/v1/assignments/{assignment_id}/stats", headers=headers)
    assert response.status_code == 200


@pytest.mark.asyncio
async def test_assignment_not_found(client, setup_data):
    """Test getting non-existent assignment."""
    data = setup_data
    token = get_token(data["instructor"].id, data["instructor"].email)
    headers = {"Authorization": f"Bearer {token}"}

    response = client.get("/api/v1/assignments/99999", headers=headers)
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_missing_authentication(client, setup_data):
    """Test endpoints require authentication."""
    response = client.get("/api/v1/assignments")
    assert response.status_code == 401
