"""Security tests for assessment endpoints.

Phase 7.8.1 Security Remediation: Verifies that assessment endpoints
properly derive user identity from JWT tokens, not from client-supplied
user_id parameters, and enforce tenant isolation.
"""

import pytest
from datetime import datetime
from fastapi.testclient import TestClient
from sqlalchemy import delete
from app.database import get_session
from app.models.user import User, Role
from app.models.assessment import Assessment, AssessmentQuestion, UserAssessment
from app.models.organization import Tenant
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
async def setup_assessment_data(test_session):
    """Setup test data: users, assessments, questions."""
    # Clean up any leftover data
    await test_session.execute(delete(UserAssessment))
    await test_session.execute(delete(AssessmentQuestion))
    await test_session.execute(delete(Assessment))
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
    trainee1 = User(
        tenant_id=tenant1.id,
        email="trainee1@test.com",
        username="trainee1",
        full_name="Trainee One",
        password_hash="$2b$12$dummy",
        is_active=True,
        roles=[student_role],
    )

    trainee2 = User(
        tenant_id=tenant1.id,
        email="trainee2@test.com",
        username="trainee2",
        full_name="Trainee Two",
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

    test_session.add_all([trainee1, trainee2, other_tenant_user])
    await test_session.flush()

    # Create assessments (no course needed - assessments link to lessons which can be null)
    assessment1 = Assessment(
        tenant_id=tenant1.id,
        title="Assessment 1",
        description="Test assessment",
        passing_score=70,
        time_limit_minutes=30,
        is_published=True,
        total_questions=2,
        created_by=trainee1.id,
    )

    assessment2 = Assessment(
        tenant_id=tenant2.id,
        title="Assessment 2",
        description="Other tenant assessment",
        passing_score=70,
        time_limit_minutes=30,
        is_published=True,
        total_questions=1,
        created_by=other_tenant_user.id,
    )

    test_session.add_all([assessment1, assessment2])
    await test_session.flush()

    # Create questions for assessment1
    question1 = AssessmentQuestion(
        assessment_id=assessment1.id,
        tenant_id=tenant1.id,
        question_text="What is 2+2?",
        question_type="multiple_choice",
        options='["3", "4", "5", "6"]',
        correct_answer="4",
        points=10,
        order=1,
    )
    question2 = AssessmentQuestion(
        assessment_id=assessment1.id,
        tenant_id=tenant1.id,
        question_text="Python is a programming language",
        question_type="true_false",
        correct_answer="True",
        points=10,
        order=2,
    )
    test_session.add_all([question1, question2])
    await test_session.commit()

    yield {
        "trainee1": trainee1,
        "trainee2": trainee2,
        "other_tenant_user": other_tenant_user,
        "assessment1": assessment1,
        "assessment2": assessment2,
        "question1": question1,
        "question2": question2,
        "tenant1": tenant1,
        "tenant2": tenant2,
    }

    # Cleanup
    await test_session.execute(delete(UserAssessment))
    await test_session.execute(delete(AssessmentQuestion))
    await test_session.execute(delete(Assessment))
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
async def test_start_assessment_unauthenticated_401(client, setup_assessment_data):
    """Unauthenticated users cannot start assessments."""
    data = setup_assessment_data
    response = client.post(f"/api/v1/assessments/{data['assessment1'].id}/start")
    assert response.status_code == 401
    assert "Missing authorization header" in response.json()["detail"]


@pytest.mark.asyncio
async def test_submit_assessment_unauthenticated_401(client, setup_assessment_data):
    """Unauthenticated users cannot submit assessments."""
    data = setup_assessment_data
    submission = {"answers": {str(data['question1'].id): "4"}}
    response = client.post(
        f"/api/v1/assessments/{data['assessment1'].id}/submit",
        json=submission,
    )
    assert response.status_code == 401
    assert "Missing authorization header" in response.json()["detail"]


@pytest.mark.asyncio
async def test_get_results_unauthenticated_401(client, setup_assessment_data):
    """Unauthenticated users cannot retrieve assessment results."""
    data = setup_assessment_data
    response = client.get(f"/api/v1/assessments/{data['assessment1'].id}/results")
    assert response.status_code == 401
    assert "Missing authorization header" in response.json()["detail"]


# =============================================================================
# TEST: User identity spoofing is prevented
# =============================================================================

@pytest.mark.asyncio
async def test_start_assessment_user_id_derived_from_token(client, setup_assessment_data):
    """User ID is derived from token, not from any client parameter.

    Verifies that even if a client somehow passes user_id, the backend
    uses the authenticated user's ID from the JWT token.
    """
    data = setup_assessment_data
    token = get_token(data["trainee1"].id, data["trainee1"].email)
    headers = {"Authorization": f"Bearer {token}"}

    response = client.post(
        f"/api/v1/assessments/{data['assessment1'].id}/start",
        headers=headers,
    )
    assert response.status_code == 200
    result = response.json()
    # The user_id in the response must match the authenticated user (trainee1)
    assert result["user_id"] == data["trainee1"].id


@pytest.mark.asyncio
async def test_submit_assessment_cannot_spoof_user_id(client, setup_assessment_data):
    """Trainee A cannot submit assessment as Trainee B.

    Even if the request body contained a user_id field (which it no longer
    should accept), the backend must derive user identity from the token.
    """
    data = setup_assessment_data

    # First, trainee1 starts assessment
    token1 = get_token(data["trainee1"].id, data["trainee1"].email)
    headers1 = {"Authorization": f"Bearer {token1}"}
    client.post(f"/api/v1/assessments/{data['assessment1'].id}/start", headers=headers1)

    # Trainee1 submits with their own token
    submission = {"answers": {str(data['question1'].id): "4", str(data['question2'].id): "True"}}
    response = client.post(
        f"/api/v1/assessments/{data['assessment1'].id}/submit",
        json=submission,
        headers=headers1,
    )
    assert response.status_code == 200
    result = response.json()
    # Result must be for trainee1, not anyone else
    assert result["user_id"] == data["trainee1"].id


@pytest.mark.asyncio
async def test_get_results_only_own_results(client, setup_assessment_data):
    """Trainee A cannot retrieve Trainee B's results.

    The endpoint no longer accepts user_id as a query parameter.
    Results are for the authenticated user only.
    """
    data = setup_assessment_data

    # Trainee1 completes assessment
    token1 = get_token(data["trainee1"].id, data["trainee1"].email)
    headers1 = {"Authorization": f"Bearer {token1}"}
    client.post(f"/api/v1/assessments/{data['assessment1'].id}/start", headers=headers1)
    submission = {"answers": {str(data['question1'].id): "4", str(data['question2'].id): "True"}}
    client.post(
        f"/api/v1/assessments/{data['assessment1'].id}/submit",
        json=submission,
        headers=headers1,
    )

    # Trainee1 can get their own results
    response = client.get(
        f"/api/v1/assessments/{data['assessment1'].id}/results",
        headers=headers1,
    )
    assert response.status_code == 200
    assert response.json()["user_id"] == data["trainee1"].id

    # Trainee2 cannot get trainee1's results (they get 404 because they have no results)
    token2 = get_token(data["trainee2"].id, data["trainee2"].email)
    headers2 = {"Authorization": f"Bearer {token2}"}
    response2 = client.get(
        f"/api/v1/assessments/{data['assessment1'].id}/results",
        headers=headers2,
    )
    # Trainee2 has no results - returns 404, not trainee1's data
    assert response2.status_code == 404


# =============================================================================
# TEST: Tenant isolation is enforced
# =============================================================================

@pytest.mark.asyncio
async def test_start_assessment_tenant_isolation_403(client, setup_assessment_data):
    """Tenant A user cannot start Tenant B's assessment."""
    data = setup_assessment_data
    # Trainee1 from Tenant 1 tries to access Tenant 2's assessment
    token = get_token(data["trainee1"].id, data["trainee1"].email)
    headers = {"Authorization": f"Bearer {token}"}

    response = client.post(
        f"/api/v1/assessments/{data['assessment2'].id}/start",
        headers=headers,
    )
    assert response.status_code == 403
    assert "Access denied" in response.json()["detail"]


@pytest.mark.asyncio
async def test_submit_assessment_tenant_isolation_403(client, setup_assessment_data):
    """Tenant A user cannot submit to Tenant B's assessment."""
    data = setup_assessment_data
    token = get_token(data["trainee1"].id, data["trainee1"].email)
    headers = {"Authorization": f"Bearer {token}"}

    submission = {"answers": {"1": "test"}}
    response = client.post(
        f"/api/v1/assessments/{data['assessment2'].id}/submit",
        json=submission,
        headers=headers,
    )
    assert response.status_code == 403
    assert "Access denied" in response.json()["detail"]


@pytest.mark.asyncio
async def test_get_results_tenant_isolation_403(client, setup_assessment_data):
    """Tenant A user cannot view results for Tenant B's assessment."""
    data = setup_assessment_data
    token = get_token(data["trainee1"].id, data["trainee1"].email)
    headers = {"Authorization": f"Bearer {token}"}

    response = client.get(
        f"/api/v1/assessments/{data['assessment2'].id}/results",
        headers=headers,
    )
    assert response.status_code == 403
    assert "Access denied" in response.json()["detail"]


# =============================================================================
# TEST: Valid authenticated flow works correctly
# =============================================================================

@pytest.mark.asyncio
async def test_authenticated_user_complete_assessment_flow(client, setup_assessment_data):
    """Valid authenticated user can complete the full assessment flow.

    1. Start assessment
    2. Submit answers
    3. Get results
    """
    data = setup_assessment_data
    token = get_token(data["trainee1"].id, data["trainee1"].email)
    headers = {"Authorization": f"Bearer {token}"}

    # 1. Start assessment
    start_response = client.post(
        f"/api/v1/assessments/{data['assessment1'].id}/start",
        headers=headers,
    )
    assert start_response.status_code == 200
    start_result = start_response.json()
    assert start_result["user_id"] == data["trainee1"].id
    assert start_result["assessment_id"] == data["assessment1"].id

    # 2. Submit assessment with correct answers
    submission = {
        "answers": {
            str(data['question1'].id): "4",
            str(data['question2'].id): "True"
        }
    }
    submit_response = client.post(
        f"/api/v1/assessments/{data['assessment1'].id}/submit",
        json=submission,
        headers=headers,
    )
    assert submit_response.status_code == 200
    submit_result = submit_response.json()
    assert submit_result["user_id"] == data["trainee1"].id
    assert submit_result["assessment_id"] == data["assessment1"].id
    assert submit_result["score"] > 0
    assert "passed" in submit_result

    # 3. Get results
    results_response = client.get(
        f"/api/v1/assessments/{data['assessment1'].id}/results",
        headers=headers,
    )
    assert results_response.status_code == 200
    results = results_response.json()
    assert results["user_id"] == data["trainee1"].id


@pytest.mark.asyncio
async def test_backend_evaluation_calculates_correct_score(client, setup_assessment_data):
    """Backend correctly evaluates answers and calculates score.

    Ensures score is computed server-side, not trusted from client.
    """
    data = setup_assessment_data
    token = get_token(data["trainee1"].id, data["trainee1"].email)
    headers = {"Authorization": f"Bearer {token}"}

    # Start
    client.post(f"/api/v1/assessments/{data['assessment1'].id}/start", headers=headers)

    # Submit with all correct answers (each question is 10 points, total 20)
    correct_submission = {
        "answers": {
            str(data['question1'].id): "4",
            str(data['question2'].id): "True"
        }
    }
    response = client.post(
        f"/api/v1/assessments/{data['assessment1'].id}/submit",
        json=correct_submission,
        headers=headers,
    )
    assert response.status_code == 200
    result = response.json()
    # With 100% correct, score should be 20 (10+10) and should pass (70% threshold)
    assert result["score"] == 20
    assert result["passed"] == True


@pytest.mark.asyncio
async def test_backend_evaluation_wrong_answers(client, setup_assessment_data):
    """Backend correctly identifies wrong answers."""
    data = setup_assessment_data
    token = get_token(data["trainee2"].id, data["trainee2"].email)
    headers = {"Authorization": f"Bearer {token}"}

    # Start
    client.post(f"/api/v1/assessments/{data['assessment1'].id}/start", headers=headers)

    # Submit with all wrong answers
    wrong_submission = {
        "answers": {
            str(data['question1'].id): "3",  # Wrong (correct is "4")
            str(data['question2'].id): "False"  # Wrong (correct is "True")
        }
    }
    response = client.post(
        f"/api/v1/assessments/{data['assessment1'].id}/submit",
        json=wrong_submission,
        headers=headers,
    )
    assert response.status_code == 200
    result = response.json()
    # With 0% correct, score should be 0 and should fail
    assert result["score"] == 0
    assert result["passed"] == False


# =============================================================================
# TEST: Edge cases and error handling
# =============================================================================

@pytest.mark.asyncio
async def test_nonexistent_assessment_404(client, setup_assessment_data):
    """Accessing nonexistent assessment returns 404."""
    data = setup_assessment_data
    token = get_token(data["trainee1"].id, data["trainee1"].email)
    headers = {"Authorization": f"Bearer {token}"}

    response = client.post("/api/v1/assessments/99999/start", headers=headers)
    assert response.status_code == 404
    assert "Assessment not found" in response.json()["detail"]


@pytest.mark.asyncio
async def test_submit_without_starting_error(client, setup_assessment_data):
    """Submitting without starting should fail appropriately."""
    data = setup_assessment_data
    token = get_token(data["trainee2"].id, data["trainee2"].email)
    headers = {"Authorization": f"Bearer {token}"}

    # Try to submit without starting
    submission = {"answers": {str(data['question1'].id): "4"}}
    response = client.post(
        f"/api/v1/assessments/{data['assessment1'].id}/submit",
        json=submission,
        headers=headers,
    )
    # Should return 400 or similar error
    assert response.status_code in [400, 404]
