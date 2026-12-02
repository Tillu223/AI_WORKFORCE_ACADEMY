"""Security tests for assignment endpoints."""

import pytest
from datetime import datetime
from fastapi.testclient import TestClient
from sqlalchemy import delete
from app.database import get_session
from app.models.user import User, Role, Permission
from app.models.assignment import Assignment, UserAssignment
from app.models.organization import Tenant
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
async def setup_data(test_session):
    """Setup test data: users, roles, assignments."""
    # First clean up any leftover data
    await test_session.execute(delete(UserAssignment))
    await test_session.execute(delete(Assignment))
    await test_session.execute(delete(User))
    await test_session.execute(delete(Role))
    await test_session.execute(delete(Tenant))
    await test_session.commit()

    # Recreate tenants for this test
    tenant1 = Tenant(organization_id=1, name="Tenant 1", slug="tenant-1", is_active=True)
    tenant2 = Tenant(organization_id=1, name="Tenant 2", slug="tenant-2", is_active=True)
    test_session.add_all([tenant1, tenant2])
    await test_session.flush()

    # Create roles (let DB auto-assign IDs)
    instructor_role = Role(tenant_id=tenant1.id, name="instructor", is_system=True)
    student_role = Role(tenant_id=tenant1.id, name="student", is_system=True)
    test_session.add(instructor_role)
    test_session.add(student_role)
    await test_session.flush()

    # Create users - same tenant (use dummy hash)
    instructor_user = User(
        tenant_id=tenant1.id,
        email="instructor@test.com",
        username="instructor",
        full_name="Instructor User",
        password_hash="$2b$12$dummy",
        is_active=True,
        roles=[instructor_role],
    )

    student_user1 = User(
        tenant_id=tenant1.id,
        email="student1@test.com",
        username="student1",
        full_name="Student One",
        password_hash="$2b$12$dummy",
        is_active=True,
        roles=[student_role],
    )

    student_user2 = User(
        tenant_id=tenant1.id,
        email="student2@test.com",
        username="student2",
        full_name="Student Two",
        password_hash="$2b$12$dummy",
        is_active=True,
        roles=[student_role],
    )

    # Create user from another tenant
    other_tenant_user = User(
        tenant_id=tenant2.id,
        email="other@test.com",
        username="other",
        full_name="Other Tenant User",
        password_hash="$2b$12$dummy",
        is_active=True,
        roles=[student_role],
    )

    test_session.add_all([instructor_user, student_user1, student_user2, other_tenant_user])
    await test_session.flush()

    # Create assignments
    assignment1 = Assignment(
        tenant_id=tenant1.id,
        title="Assignment 1",
        description="Test assignment",
        max_score=100,
        is_published=True,
        created_by=instructor_user.id,
    )

    assignment2 = Assignment(
        tenant_id=tenant2.id,
        title="Assignment 2",
        description="Other tenant assignment",
        max_score=100,
        is_published=True,
        created_by=other_tenant_user.id,
    )

    test_session.add_all([assignment1, assignment2])
    await test_session.commit()

    yield {
        "instructor": instructor_user,
        "student1": student_user1,
        "student2": student_user2,
        "other_tenant_user": other_tenant_user,
        "assignment1": assignment1,
        "assignment2": assignment2,
    }

    # Cleanup after test
    await test_session.execute(delete(UserAssignment))
    await test_session.execute(delete(Assignment))
    await test_session.execute(delete(User))
    await test_session.execute(delete(Role))
    await test_session.execute(delete(Tenant))
    await test_session.commit()


def get_token(user_id: int, email: str) -> str:
    """Generate JWT token for testing."""
    return create_access_token({"sub": str(user_id), "email": email})


@pytest.mark.asyncio
async def test_assign_authorized_instructor_same_tenant(client, setup_data):
    """Instructor can assign within their tenant."""
    data = setup_data
    token = get_token(data["instructor"].id, data["instructor"].email)
    headers = {"Authorization": f"Bearer {token}"}

    response = client.post(
        f"/api/v1/assignments/{data['assignment1'].id}/assign?target_user_id={data['student1'].id}",
        headers=headers,
    )
    assert response.status_code == 200
    result = response.json()
    assert result["user_id"] == data["student1"].id
    assert result["assignment_id"] == data["assignment1"].id
    assert result["tenant_id"] == 1


@pytest.mark.asyncio
async def test_assign_unauthorized_student_cannot_assign(client, setup_data):
    """Student cannot assign work to others."""
    data = setup_data
    token = get_token(data["student1"].id, data["student1"].email)
    headers = {"Authorization": f"Bearer {token}"}

    response = client.post(
        f"/api/v1/assignments/{data['assignment1'].id}/assign?target_user_id={data['student2'].id}",
        headers=headers,
    )
    assert response.status_code == 403
    assert "Only instructors and admins" in response.json()["detail"]


@pytest.mark.asyncio
async def test_assign_missing_authentication_401(client, setup_data):
    """Missing authentication returns 401."""
    data = setup_data
    response = client.post(
        f"/api/v1/assignments/{data['assignment1'].id}/assign?target_user_id={data['student1'].id}",
    )
    assert response.status_code == 401
    assert "Missing authorization header" in response.json()["detail"]


@pytest.mark.asyncio
async def test_assign_across_tenant_boundary_403(client, setup_data):
    """Cannot assign across tenant boundaries."""
    data = setup_data
    token = get_token(data["instructor"].id, data["instructor"].email)
    headers = {"Authorization": f"Bearer {token}"}

    response = client.post(
        f"/api/v1/assignments/{data['assignment1'].id}/assign?target_user_id={data['other_tenant_user'].id}",
        headers=headers,
    )
    assert response.status_code == 403
    assert "tenant boundaries" in response.json()["detail"]


@pytest.mark.asyncio
async def test_assign_to_other_tenant_assignment_404(client, setup_data):
    """Cannot assign other tenant's assignment (404 to avoid leaking)."""
    data = setup_data
    token = get_token(data["instructor"].id, data["instructor"].email)
    headers = {"Authorization": f"Bearer {token}"}

    response = client.post(
        f"/api/v1/assignments/{data['assignment2'].id}/assign?target_user_id={data['student1'].id}",
        headers=headers,
    )
    assert response.status_code == 404
    assert "Assignment not found" in response.json()["detail"]


@pytest.mark.asyncio
async def test_assign_nonexistent_target_user_404(client, setup_data):
    """Assigning to nonexistent user returns 404."""
    data = setup_data
    token = get_token(data["instructor"].id, data["instructor"].email)
    headers = {"Authorization": f"Bearer {token}"}

    response = client.post(
        f"/api/v1/assignments/{data['assignment1'].id}/assign?target_user_id=99999",
        headers=headers,
    )
    assert response.status_code == 404
    assert "Target user not found" in response.json()["detail"]


@pytest.mark.asyncio
async def test_submit_authenticated_user_submits_own_work(client, setup_data):
    """Authenticated user can submit their own assignment."""
    data = setup_data
    token = get_token(data["student1"].id, data["student1"].email)
    headers = {"Authorization": f"Bearer {token}"}

    # First assign
    assign_token = get_token(data["instructor"].id, data["instructor"].email)
    assign_headers = {"Authorization": f"Bearer {assign_token}"}
    client.post(
        f"/api/v1/assignments/{data['assignment1'].id}/assign?target_user_id={data['student1'].id}",
        headers=assign_headers,
    )

    # Then submit
    submission_data = {
        "user_id": data["student1"].id,
        "assignment_id": data["assignment1"].id,
        "submission_text": "My answer",
    }
    response = client.post(
        f"/api/v1/assignments/{data['assignment1'].id}/submit",
        json=submission_data,
        headers=headers,
    )
    assert response.status_code == 200
    result = response.json()
    assert result["is_submitted"] == True
    assert result["user_id"] == data["student1"].id


@pytest.mark.asyncio
async def test_submit_missing_auth_401(client, setup_data):
    """Submit without authentication returns 401."""
    data = setup_data
    submission_data = {
        "user_id": data["student1"].id,
        "assignment_id": data["assignment1"].id,
        "submission_text": "My answer",
    }
    response = client.post(
        f"/api/v1/assignments/{data['assignment1'].id}/submit",
        json=submission_data,
    )
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_submit_other_tenant_assignment_404(client, setup_data):
    """Cannot submit other tenant's assignment (404 to avoid leaking)."""
    data = setup_data
    token = get_token(data["student1"].id, data["student1"].email)
    headers = {"Authorization": f"Bearer {token}"}

    submission_data = {
        "user_id": data["student1"].id,
        "assignment_id": data["assignment2"].id,
        "submission_text": "My answer",
    }
    response = client.post(
        f"/api/v1/assignments/{data['assignment2'].id}/submit",
        json=submission_data,
        headers=headers,
    )
    assert response.status_code == 404
    assert "Assignment not found" in response.json()["detail"]


@pytest.mark.asyncio
async def test_grade_authorized_instructor(client, setup_data):
    """Instructor can grade work in their tenant."""
    data = setup_data
    instructor_token = get_token(data["instructor"].id, data["instructor"].email)
    instructor_headers = {"Authorization": f"Bearer {instructor_token}"}

    # Assign first
    client.post(
        f"/api/v1/assignments/{data['assignment1'].id}/assign?target_user_id={data['student1'].id}",
        headers=instructor_headers,
    )

    # Grade
    grade_data = {"score": 85, "feedback": "Good work"}
    response = client.post(
        f"/api/v1/assignments/{data['assignment1'].id}/grade/{data['student1'].id}",
        json=grade_data,
        headers=instructor_headers,
    )
    assert response.status_code == 200
    result = response.json()
    assert result["is_graded"] == True
    assert result["score"] == 85


@pytest.mark.asyncio
async def test_grade_unauthorized_student_403(client, setup_data):
    """Student cannot grade work."""
    data = setup_data
    student_token = get_token(data["student1"].id, data["student1"].email)
    student_headers = {"Authorization": f"Bearer {student_token}"}

    grade_data = {"score": 85, "feedback": "Good work"}
    response = client.post(
        f"/api/v1/assignments/{data['assignment1'].id}/grade/{data['student2'].id}",
        json=grade_data,
        headers=student_headers,
    )
    assert response.status_code == 403
    assert "Only instructors and admins" in response.json()["detail"]


@pytest.mark.asyncio
async def test_grade_missing_auth_401(client, setup_data):
    """Grade without authentication returns 401."""
    data = setup_data
    grade_data = {"score": 85, "feedback": "Good work"}
    response = client.post(
        f"/api/v1/assignments/{data['assignment1'].id}/grade/{data['student1'].id}",
        json=grade_data,
    )
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_grade_other_tenant_user_404(client, setup_data):
    """Cannot grade user from other tenant (404 to avoid leaking)."""
    data = setup_data
    token = get_token(data["instructor"].id, data["instructor"].email)
    headers = {"Authorization": f"Bearer {token}"}

    grade_data = {"score": 85, "feedback": "Good work"}
    response = client.post(
        f"/api/v1/assignments/{data['assignment1'].id}/grade/{data['other_tenant_user'].id}",
        json=grade_data,
        headers=headers,
    )
    assert response.status_code == 404
    assert "User not found" in response.json()["detail"]


@pytest.mark.asyncio
async def test_grade_other_tenant_assignment_404(client, setup_data):
    """Cannot grade other tenant's assignment (404 to avoid leaking)."""
    data = setup_data
    token = get_token(data["instructor"].id, data["instructor"].email)
    headers = {"Authorization": f"Bearer {token}"}

    grade_data = {"score": 85, "feedback": "Good work"}
    response = client.post(
        f"/api/v1/assignments/{data['assignment2'].id}/grade/{data['other_tenant_user'].id}",
        json=grade_data,
        headers=headers,
    )
    assert response.status_code == 404
