"""Security tests for enrollment endpoints.

Phase 7.9.1: User Enrollment Management

Verifies that enrollment endpoints:
1. Properly derive user identity from JWT tokens (not client-supplied)
2. Enforce tenant isolation (403 for cross-tenant access)
3. Require authentication (401 for unauthenticated requests)
4. Prevent identity spoofing
"""

import pytest
from datetime import datetime
from fastapi.testclient import TestClient
from sqlalchemy import delete
from app.database import get_session
from app.models.user import User, Role
from app.models.organization import Tenant
from app.models.learning import LearningPath, Course
from app.models.enrollment import CourseEnrollment, LearningPathEnrollment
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
async def setup_enrollment_data(test_session):
    """Setup test data: tenants, users, learning paths, courses."""
    # Clean up any leftover data
    await test_session.execute(delete(CourseEnrollment))
    await test_session.execute(delete(LearningPathEnrollment))
    await test_session.execute(delete(Course))
    await test_session.execute(delete(LearningPath))
    await test_session.execute(delete(User))
    await test_session.execute(delete(Role))
    await test_session.execute(delete(Tenant))
    await test_session.commit()

    # Create tenants
    tenant1 = Tenant(organization_id=1, name="Tenant 1", slug="tenant-1", is_active=True)
    tenant2 = Tenant(organization_id=1, name="Tenant 2", slug="tenant-2", is_active=True)
    test_session.add_all([tenant1, tenant2])
    await test_session.flush()

    # Create roles
    student_role = Role(tenant_id=tenant1.id, name="student", is_system=True)
    test_session.add(student_role)
    await test_session.flush()

    # Create users - Tenant 1
    user1 = User(
        tenant_id=tenant1.id,
        email="user1@test.com",
        username="user1",
        full_name="User One",
        password_hash="$2b$12$dummy",
        is_active=True,
        roles=[student_role],
    )

    user2 = User(
        tenant_id=tenant1.id,
        email="user2@test.com",
        username="user2",
        full_name="User Two",
        password_hash="$2b$12$dummy",
        is_active=True,
        roles=[student_role],
    )

    # Create user from Tenant 2
    other_tenant_user = User(
        tenant_id=tenant2.id,
        email="other@test.com",
        username="other",
        full_name="Other Tenant User",
        password_hash="$2b$12$dummy",
        is_active=True,
        roles=[student_role],
    )

    test_session.add_all([user1, user2, other_tenant_user])
    await test_session.flush()

    # Create learning paths
    learning_path1 = LearningPath(
        tenant_id=tenant1.id,
        title="Learning Path 1",
        description="Test learning path",
        difficulty_level="beginner",
        estimated_hours=10,
        is_published=True,
        created_by=user1.id,
    )

    learning_path2 = LearningPath(
        tenant_id=tenant2.id,
        title="Learning Path 2",
        description="Other tenant learning path",
        difficulty_level="intermediate",
        estimated_hours=20,
        is_published=True,
        created_by=other_tenant_user.id,
    )

    test_session.add_all([learning_path1, learning_path2])
    await test_session.flush()

    # Create courses
    course1 = Course(
        tenant_id=tenant1.id,
        learning_path_id=learning_path1.id,
        title="Course 1",
        description="Test course",
        order=1,
        estimated_hours=5,
        is_published=True,
        created_by=user1.id,
    )

    course2 = Course(
        tenant_id=tenant2.id,
        learning_path_id=learning_path2.id,
        title="Course 2",
        description="Other tenant course",
        order=1,
        estimated_hours=10,
        is_published=True,
        created_by=other_tenant_user.id,
    )

    test_session.add_all([course1, course2])
    await test_session.commit()

    yield {
        "user1": user1,
        "user2": user2,
        "other_tenant_user": other_tenant_user,
        "learning_path1": learning_path1,
        "learning_path2": learning_path2,
        "course1": course1,
        "course2": course2,
        "tenant1": tenant1,
        "tenant2": tenant2,
    }

    # Cleanup
    await test_session.execute(delete(CourseEnrollment))
    await test_session.execute(delete(LearningPathEnrollment))
    await test_session.execute(delete(Course))
    await test_session.execute(delete(LearningPath))
    await test_session.execute(delete(User))
    await test_session.execute(delete(Role))
    await test_session.execute(delete(Tenant))
    await test_session.commit()


def get_token(user_id: int, email: str) -> str:
    """Generate JWT token for testing."""
    return create_access_token({"sub": str(user_id), "email": email})


# =============================================================================
# TEST: Unauthenticated users are blocked (401)
# =============================================================================


@pytest.mark.asyncio
async def test_get_my_enrollments_unauthenticated_401(client, setup_enrollment_data):
    """Unauthenticated users cannot get enrollments."""
    response = client.get("/api/v1/enrollments/me")
    assert response.status_code == 401
    assert "Missing authorization header" in response.json()["detail"]


@pytest.mark.asyncio
async def test_enroll_learning_path_unauthenticated_401(client, setup_enrollment_data):
    """Unauthenticated users cannot enroll in learning paths."""
    data = setup_enrollment_data
    response = client.post(f"/api/v1/enrollments/learning-paths/{data['learning_path1'].id}")
    assert response.status_code == 401
    assert "Missing authorization header" in response.json()["detail"]


@pytest.mark.asyncio
async def test_enroll_course_unauthenticated_401(client, setup_enrollment_data):
    """Unauthenticated users cannot enroll in courses."""
    data = setup_enrollment_data
    response = client.post(f"/api/v1/enrollments/courses/{data['course1'].id}")
    assert response.status_code == 401
    assert "Missing authorization header" in response.json()["detail"]


@pytest.mark.asyncio
async def test_unenroll_learning_path_unauthenticated_401(client, setup_enrollment_data):
    """Unauthenticated users cannot unenroll from learning paths."""
    data = setup_enrollment_data
    response = client.delete(f"/api/v1/enrollments/learning-paths/{data['learning_path1'].id}")
    assert response.status_code == 401
    assert "Missing authorization header" in response.json()["detail"]


@pytest.mark.asyncio
async def test_unenroll_course_unauthenticated_401(client, setup_enrollment_data):
    """Unauthenticated users cannot unenroll from courses."""
    data = setup_enrollment_data
    response = client.delete(f"/api/v1/enrollments/courses/{data['course1'].id}")
    assert response.status_code == 401
    assert "Missing authorization header" in response.json()["detail"]


# =============================================================================
# TEST: User identity is derived from JWT token (not client-supplied)
# =============================================================================


@pytest.mark.asyncio
async def test_enroll_learning_path_user_id_from_token(client, setup_enrollment_data):
    """User ID is derived from JWT token, not from any client parameter."""
    data = setup_enrollment_data
    token = get_token(data["user1"].id, data["user1"].email)
    headers = {"Authorization": f"Bearer {token}"}

    response = client.post(
        f"/api/v1/enrollments/learning-paths/{data['learning_path1'].id}",
        headers=headers,
    )
    assert response.status_code == 201
    result = response.json()
    # The user_id in the response must match the authenticated user (user1)
    assert result["user_id"] == data["user1"].id
    assert result["tenant_id"] == data["user1"].tenant_id


@pytest.mark.asyncio
async def test_enroll_course_user_id_from_token(client, setup_enrollment_data):
    """User ID is derived from JWT token for course enrollment."""
    data = setup_enrollment_data
    token = get_token(data["user1"].id, data["user1"].email)
    headers = {"Authorization": f"Bearer {token}"}

    response = client.post(
        f"/api/v1/enrollments/courses/{data['course1'].id}",
        headers=headers,
    )
    assert response.status_code == 201
    result = response.json()
    assert result["user_id"] == data["user1"].id
    assert result["tenant_id"] == data["user1"].tenant_id


@pytest.mark.asyncio
async def test_get_my_enrollments_returns_only_own_data(client, setup_enrollment_data):
    """GET /enrollments/me returns only the authenticated user's enrollments."""
    data = setup_enrollment_data

    # User1 enrolls in learning path
    token1 = get_token(data["user1"].id, data["user1"].email)
    headers1 = {"Authorization": f"Bearer {token1}"}
    client.post(
        f"/api/v1/enrollments/learning-paths/{data['learning_path1'].id}",
        headers=headers1,
    )

    # User1's enrollments
    response1 = client.get("/api/v1/enrollments/me", headers=headers1)
    assert response1.status_code == 200
    result1 = response1.json()
    assert len(result1["learning_paths"]) == 1
    assert result1["learning_paths"][0]["user_id"] == data["user1"].id

    # User2's enrollments should be empty (they haven't enrolled)
    token2 = get_token(data["user2"].id, data["user2"].email)
    headers2 = {"Authorization": f"Bearer {token2}"}
    response2 = client.get("/api/v1/enrollments/me", headers=headers2)
    assert response2.status_code == 200
    result2 = response2.json()
    assert len(result2["learning_paths"]) == 0


# =============================================================================
# TEST: Tenant isolation is enforced (403)
# =============================================================================


@pytest.mark.asyncio
async def test_enroll_learning_path_tenant_isolation_403(client, setup_enrollment_data):
    """Users cannot enroll in learning paths from other tenants."""
    data = setup_enrollment_data
    # User1 from Tenant 1 tries to enroll in Tenant 2's learning path
    token = get_token(data["user1"].id, data["user1"].email)
    headers = {"Authorization": f"Bearer {token}"}

    response = client.post(
        f"/api/v1/enrollments/learning-paths/{data['learning_path2'].id}",
        headers=headers,
    )
    assert response.status_code == 403
    assert "Access denied" in response.json()["detail"]


@pytest.mark.asyncio
async def test_enroll_course_tenant_isolation_403(client, setup_enrollment_data):
    """Users cannot enroll in courses from other tenants."""
    data = setup_enrollment_data
    token = get_token(data["user1"].id, data["user1"].email)
    headers = {"Authorization": f"Bearer {token}"}

    response = client.post(
        f"/api/v1/enrollments/courses/{data['course2'].id}",
        headers=headers,
    )
    assert response.status_code == 403
    assert "Access denied" in response.json()["detail"]


# =============================================================================
# TEST: Identity spoofing is prevented
# =============================================================================


@pytest.mark.asyncio
async def test_cannot_view_other_users_enrollment_via_my_enrollments(
    client, setup_enrollment_data
):
    """User A cannot see User B's enrollments via /me endpoint."""
    data = setup_enrollment_data

    # User1 enrolls
    token1 = get_token(data["user1"].id, data["user1"].email)
    headers1 = {"Authorization": f"Bearer {token1}"}
    client.post(
        f"/api/v1/enrollments/learning-paths/{data['learning_path1'].id}",
        headers=headers1,
    )

    # User2 tries to get enrollments (should not see User1's)
    token2 = get_token(data["user2"].id, data["user2"].email)
    headers2 = {"Authorization": f"Bearer {token2}"}
    response = client.get("/api/v1/enrollments/me", headers=headers2)
    assert response.status_code == 200
    result = response.json()

    # User2 should see empty list, not User1's enrollments
    assert len(result["learning_paths"]) == 0


@pytest.mark.asyncio
async def test_cannot_unenroll_other_user(client, setup_enrollment_data):
    """User A cannot unenroll User B from a learning path."""
    data = setup_enrollment_data

    # User1 enrolls
    token1 = get_token(data["user1"].id, data["user1"].email)
    headers1 = {"Authorization": f"Bearer {token1}"}
    client.post(
        f"/api/v1/enrollments/learning-paths/{data['learning_path1'].id}",
        headers=headers1,
    )

    # User2 tries to unenroll from same learning path (they're not enrolled)
    token2 = get_token(data["user2"].id, data["user2"].email)
    headers2 = {"Authorization": f"Bearer {token2}"}
    response = client.delete(
        f"/api/v1/enrollments/learning-paths/{data['learning_path1'].id}",
        headers=headers2,
    )
    # User2 gets 404 because THEY are not enrolled (not User1)
    assert response.status_code == 404

    # Verify User1's enrollment still exists
    response1 = client.get("/api/v1/enrollments/me", headers=headers1)
    assert len(response1.json()["learning_paths"]) == 1


# =============================================================================
# TEST: Valid authenticated flow works correctly
# =============================================================================


@pytest.mark.asyncio
async def test_complete_learning_path_enrollment_flow(client, setup_enrollment_data):
    """Valid authenticated user can complete the full enrollment flow."""
    data = setup_enrollment_data
    token = get_token(data["user1"].id, data["user1"].email)
    headers = {"Authorization": f"Bearer {token}"}

    # 1. Check not enrolled
    check_response = client.get(
        f"/api/v1/enrollments/learning-paths/{data['learning_path1'].id}/check",
        headers=headers,
    )
    assert check_response.status_code == 200
    assert check_response.json()["enrolled"] == False

    # 2. Enroll
    enroll_response = client.post(
        f"/api/v1/enrollments/learning-paths/{data['learning_path1'].id}",
        headers=headers,
    )
    assert enroll_response.status_code == 201
    enrollment = enroll_response.json()
    assert enrollment["user_id"] == data["user1"].id
    assert enrollment["learning_path_id"] == data["learning_path1"].id
    assert enrollment["status"] == "enrolled"

    # 3. Check enrolled
    check_response2 = client.get(
        f"/api/v1/enrollments/learning-paths/{data['learning_path1'].id}/check",
        headers=headers,
    )
    assert check_response2.status_code == 200
    assert check_response2.json()["enrolled"] == True

    # 4. Get enrollment details
    get_response = client.get(
        f"/api/v1/enrollments/learning-paths/{data['learning_path1'].id}",
        headers=headers,
    )
    assert get_response.status_code == 200
    assert get_response.json()["user_id"] == data["user1"].id

    # 5. Verify in my enrollments
    my_response = client.get("/api/v1/enrollments/me", headers=headers)
    assert my_response.status_code == 200
    assert len(my_response.json()["learning_paths"]) == 1

    # 6. Unenroll
    unenroll_response = client.delete(
        f"/api/v1/enrollments/learning-paths/{data['learning_path1'].id}",
        headers=headers,
    )
    assert unenroll_response.status_code == 204

    # 7. Verify unenrolled
    check_response3 = client.get(
        f"/api/v1/enrollments/learning-paths/{data['learning_path1'].id}/check",
        headers=headers,
    )
    assert check_response3.json()["enrolled"] == False


@pytest.mark.asyncio
async def test_complete_course_enrollment_flow(client, setup_enrollment_data):
    """Valid authenticated user can complete the full course enrollment flow."""
    data = setup_enrollment_data
    token = get_token(data["user1"].id, data["user1"].email)
    headers = {"Authorization": f"Bearer {token}"}

    # 1. Check not enrolled
    check_response = client.get(
        f"/api/v1/enrollments/courses/{data['course1'].id}/check",
        headers=headers,
    )
    assert check_response.status_code == 200
    assert check_response.json()["enrolled"] == False

    # 2. Enroll
    enroll_response = client.post(
        f"/api/v1/enrollments/courses/{data['course1'].id}",
        headers=headers,
    )
    assert enroll_response.status_code == 201
    enrollment = enroll_response.json()
    assert enrollment["user_id"] == data["user1"].id
    assert enrollment["course_id"] == data["course1"].id
    assert enrollment["status"] == "enrolled"

    # 3. Check enrolled
    check_response2 = client.get(
        f"/api/v1/enrollments/courses/{data['course1'].id}/check",
        headers=headers,
    )
    assert check_response2.status_code == 200
    assert check_response2.json()["enrolled"] == True

    # 4. Get enrollment details
    get_response = client.get(
        f"/api/v1/enrollments/courses/{data['course1'].id}",
        headers=headers,
    )
    assert get_response.status_code == 200
    assert get_response.json()["user_id"] == data["user1"].id

    # 5. Verify in my enrollments
    my_response = client.get("/api/v1/enrollments/me", headers=headers)
    assert my_response.status_code == 200
    assert len(my_response.json()["courses"]) == 1

    # 6. Unenroll
    unenroll_response = client.delete(
        f"/api/v1/enrollments/courses/{data['course1'].id}",
        headers=headers,
    )
    assert unenroll_response.status_code == 204

    # 7. Verify unenrolled
    check_response3 = client.get(
        f"/api/v1/enrollments/courses/{data['course1'].id}/check",
        headers=headers,
    )
    assert check_response3.json()["enrolled"] == False


# =============================================================================
# TEST: Edge cases and error handling
# =============================================================================


@pytest.mark.asyncio
async def test_enroll_nonexistent_learning_path_400(client, setup_enrollment_data):
    """Enrolling in nonexistent learning path returns 400."""
    data = setup_enrollment_data
    token = get_token(data["user1"].id, data["user1"].email)
    headers = {"Authorization": f"Bearer {token}"}

    response = client.post(
        "/api/v1/enrollments/learning-paths/99999",
        headers=headers,
    )
    assert response.status_code == 400
    assert "not found" in response.json()["detail"].lower()


@pytest.mark.asyncio
async def test_enroll_nonexistent_course_400(client, setup_enrollment_data):
    """Enrolling in nonexistent course returns 400."""
    data = setup_enrollment_data
    token = get_token(data["user1"].id, data["user1"].email)
    headers = {"Authorization": f"Bearer {token}"}

    response = client.post(
        "/api/v1/enrollments/courses/99999",
        headers=headers,
    )
    assert response.status_code == 400
    assert "not found" in response.json()["detail"].lower()


@pytest.mark.asyncio
async def test_duplicate_enrollment_prevented(client, setup_enrollment_data):
    """Cannot enroll twice in the same learning path."""
    data = setup_enrollment_data
    token = get_token(data["user1"].id, data["user1"].email)
    headers = {"Authorization": f"Bearer {token}"}

    # First enrollment
    response1 = client.post(
        f"/api/v1/enrollments/learning-paths/{data['learning_path1'].id}",
        headers=headers,
    )
    assert response1.status_code == 201

    # Second enrollment attempt
    response2 = client.post(
        f"/api/v1/enrollments/learning-paths/{data['learning_path1'].id}",
        headers=headers,
    )
    assert response2.status_code == 400
    assert "already enrolled" in response2.json()["detail"].lower()


@pytest.mark.asyncio
async def test_unenroll_when_not_enrolled_404(client, setup_enrollment_data):
    """Unenrolling when not enrolled returns 404."""
    data = setup_enrollment_data
    token = get_token(data["user1"].id, data["user1"].email)
    headers = {"Authorization": f"Bearer {token}"}

    response = client.delete(
        f"/api/v1/enrollments/learning-paths/{data['learning_path1'].id}",
        headers=headers,
    )
    assert response.status_code == 404
    assert "not enrolled" in response.json()["detail"].lower()


@pytest.mark.asyncio
async def test_get_enrollment_when_not_enrolled_404(client, setup_enrollment_data):
    """Getting enrollment details when not enrolled returns 404."""
    data = setup_enrollment_data
    token = get_token(data["user1"].id, data["user1"].email)
    headers = {"Authorization": f"Bearer {token}"}

    response = client.get(
        f"/api/v1/enrollments/learning-paths/{data['learning_path1'].id}",
        headers=headers,
    )
    assert response.status_code == 404
    assert "not enrolled" in response.json()["detail"].lower()
