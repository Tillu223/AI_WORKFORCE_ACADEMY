"""Tests for chat endpoints.

Phase 9A Security Remediation: Tests updated to use JWT authentication.
All endpoints now derive user/tenant identity from JWT tokens.
"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import delete
from app.main import app
from app.database import get_session
from app.models.user import User, Role
from app.models.organization import Tenant, Organization
from app.models.chat import ChatSession, ChatMessage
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
    """Create test data."""
    await test_session.execute(delete(ChatMessage))
    await test_session.execute(delete(ChatSession))
    await test_session.execute(delete(User))
    await test_session.execute(delete(Role))
    await test_session.execute(delete(Tenant))
    await test_session.execute(delete(Organization))
    await test_session.commit()

    org1 = Organization(name="Org 1", is_active=True)
    org2 = Organization(name="Org 2", is_active=True)
    test_session.add_all([org1, org2])
    await test_session.flush()

    tenant1 = Tenant(organization_id=org1.id, name="Tenant 1", slug="tenant-1", is_active=True)
    tenant2 = Tenant(organization_id=org2.id, name="Tenant 2", slug="tenant-2", is_active=True)
    test_session.add_all([tenant1, tenant2])
    await test_session.flush()

    role1 = Role(tenant_id=tenant1.id, name="student", is_system=True)
    role2 = Role(tenant_id=tenant2.id, name="student", is_system=True)
    test_session.add_all([role1, role2])
    await test_session.flush()

    user1 = User(
        tenant_id=tenant1.id,
        email="user1@test.com",
        username="user1",
        full_name="User One",
        password_hash="$2b$12$dummy",
        is_active=True,
        roles=[role1],
    )
    user2 = User(
        tenant_id=tenant2.id,
        email="user2@test.com",
        username="user2",
        full_name="User Two",
        password_hash="$2b$12$dummy",
        is_active=True,
        roles=[role2],
    )
    test_session.add_all([user1, user2])
    await test_session.commit()

    yield {
        "tenant1": tenant1,
        "tenant2": tenant2,
        "user1": user1,
        "user2": user2,
    }

    await test_session.execute(delete(ChatMessage))
    await test_session.execute(delete(ChatSession))
    await test_session.execute(delete(User))
    await test_session.execute(delete(Role))
    await test_session.execute(delete(Tenant))
    await test_session.execute(delete(Organization))
    await test_session.commit()


def get_token(user_id: int, email: str) -> str:
    """Generate JWT token."""
    return create_access_token({"sub": str(user_id), "email": email})


@pytest.mark.asyncio
async def test_create_session(client, setup_data):
    """Test creating chat session."""
    data = setup_data
    token = get_token(data["user1"].id, data["user1"].email)
    headers = {"Authorization": f"Bearer {token}"}

    response = client.post(
        "/api/v1/chat/sessions",
        json={"title": "Learning", "context": "Python"},
        headers=headers,
    )
    assert response.status_code == 200
    result = response.json()
    assert result["title"] == "Learning"
    assert result["is_active"] == True


@pytest.mark.asyncio
async def test_list_user_sessions(client, setup_data):
    """Test listing user sessions."""
    data = setup_data
    token = get_token(data["user1"].id, data["user1"].email)
    headers = {"Authorization": f"Bearer {token}"}

    for i in range(2):
        client.post(
            "/api/v1/chat/sessions",
            json={"title": f"Session {i}", "context": "Test"},
            headers=headers,
        )

    response = client.get("/api/v1/chat/sessions", headers=headers)
    assert response.status_code == 200
    result = response.json()
    assert len(result) >= 2


@pytest.mark.asyncio
async def test_get_session(client, setup_data):
    """Test getting single session."""
    data = setup_data
    token = get_token(data["user1"].id, data["user1"].email)
    headers = {"Authorization": f"Bearer {token}"}

    create_resp = client.post(
        "/api/v1/chat/sessions",
        json={"title": "Test", "context": "Test"},
        headers=headers,
    )
    session_id = create_resp.json()["id"]

    response = client.get(f"/api/v1/chat/sessions/{session_id}", headers=headers)
    assert response.status_code == 200
    result = response.json()
    assert result["id"] == session_id


@pytest.mark.asyncio
async def test_get_session_not_found(client, setup_data):
    """Test getting nonexistent session."""
    data = setup_data
    token = get_token(data["user1"].id, data["user1"].email)
    headers = {"Authorization": f"Bearer {token}"}

    response = client.get("/api/v1/chat/sessions/9999", headers=headers)
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_send_message(client, setup_data):
    """Test sending message to session."""
    data = setup_data
    token = get_token(data["user1"].id, data["user1"].email)
    headers = {"Authorization": f"Bearer {token}"}

    create_resp = client.post(
        "/api/v1/chat/sessions",
        json={"title": "Test", "context": "Python"},
        headers=headers,
    )
    session_id = create_resp.json()["id"]

    response = client.post(
        f"/api/v1/chat/sessions/{session_id}/messages",
        json={"message": "How to learn Python?", "use_rag": False},
        headers=headers,
    )
    assert response.status_code == 200
    result = response.json()
    assert "assistant_message" in result
    assert result["session_id"] == session_id


@pytest.mark.asyncio
async def test_send_message_nonexistent_session(client, setup_data):
    """Test sending to nonexistent session."""
    data = setup_data
    token = get_token(data["user1"].id, data["user1"].email)
    headers = {"Authorization": f"Bearer {token}"}

    response = client.post(
        "/api/v1/chat/sessions/9999/messages",
        json={"message": "Test", "use_rag": False},
        headers=headers,
    )
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_send_message_with_rag(client, setup_data):
    """Test sending message with RAG."""
    data = setup_data
    token = get_token(data["user1"].id, data["user1"].email)
    headers = {"Authorization": f"Bearer {token}"}

    create_resp = client.post(
        "/api/v1/chat/sessions",
        json={"title": "Test", "context": "Machine Learning"},
        headers=headers,
    )
    session_id = create_resp.json()["id"]

    response = client.post(
        f"/api/v1/chat/sessions/{session_id}/messages",
        json={"message": "Explain neural networks", "use_rag": True},
        headers=headers,
    )
    assert response.status_code == 200
    result = response.json()
    assert result["source_documents"] is not None


@pytest.mark.asyncio
async def test_close_session(client, setup_data):
    """Test closing session."""
    data = setup_data
    token = get_token(data["user1"].id, data["user1"].email)
    headers = {"Authorization": f"Bearer {token}"}

    create_resp = client.post(
        "/api/v1/chat/sessions",
        json={"title": "Test", "context": "Test"},
        headers=headers,
    )
    session_id = create_resp.json()["id"]

    response = client.delete(f"/api/v1/chat/sessions/{session_id}", headers=headers)
    assert response.status_code == 200


@pytest.mark.asyncio
async def test_close_nonexistent_session(client, setup_data):
    """Test closing nonexistent session."""
    data = setup_data
    token = get_token(data["user1"].id, data["user1"].email)
    headers = {"Authorization": f"Bearer {token}"}

    response = client.delete("/api/v1/chat/sessions/9999", headers=headers)
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_get_stats(client, setup_data):
    """Test getting chat statistics."""
    data = setup_data
    token = get_token(data["user1"].id, data["user1"].email)
    headers = {"Authorization": f"Bearer {token}"}

    create_resp = client.post(
        "/api/v1/chat/sessions",
        json={"title": "Test", "context": "Test"},
        headers=headers,
    )
    session_id = create_resp.json()["id"]

    client.post(
        f"/api/v1/chat/sessions/{session_id}/messages",
        json={"message": "Test", "use_rag": False},
        headers=headers,
    )

    response = client.get("/api/v1/chat/stats", headers=headers)
    assert response.status_code == 200
    result = response.json()
    assert "total_sessions" in result
    assert "total_messages" in result
    assert "total_tokens_used" in result


@pytest.mark.asyncio
async def test_multi_tenant_isolation(client, setup_data):
    """Test multi-tenant isolation."""
    data = setup_data
    token1 = get_token(data["user1"].id, data["user1"].email)
    token2 = get_token(data["user2"].id, data["user2"].email)
    headers1 = {"Authorization": f"Bearer {token1}"}
    headers2 = {"Authorization": f"Bearer {token2}"}

    t1_resp = client.post(
        "/api/v1/chat/sessions",
        json={"title": "T1 Session", "context": "Test"},
        headers=headers1,
    )
    t2_resp = client.post(
        "/api/v1/chat/sessions",
        json={"title": "T2 Session", "context": "Test"},
        headers=headers2,
    )

    t1_id = t1_resp.json()["id"]
    t2_id = t2_resp.json()["id"]

    t1_sessions = client.get("/api/v1/chat/sessions", headers=headers1).json()
    t2_sessions = client.get("/api/v1/chat/sessions", headers=headers2).json()

    t1_ids = [s["id"] for s in t1_sessions]
    t2_ids = [s["id"] for s in t2_sessions]

    assert t1_id in t1_ids
    assert t1_id not in t2_ids
    assert t2_id in t2_ids
    assert t2_id not in t1_ids


@pytest.mark.asyncio
async def test_session_pagination(client, setup_data):
    """Test pagination of sessions."""
    data = setup_data
    token = get_token(data["user1"].id, data["user1"].email)
    headers = {"Authorization": f"Bearer {token}"}

    for i in range(5):
        client.post(
            "/api/v1/chat/sessions",
            json={"title": f"Session {i}", "context": "Test"},
            headers=headers,
        )

    page1 = client.get(
        "/api/v1/chat/sessions",
        params={"skip": 0, "limit": 2},
        headers=headers,
    ).json()

    page2 = client.get(
        "/api/v1/chat/sessions",
        params={"skip": 2, "limit": 2},
        headers=headers,
    ).json()

    assert len(page1) == 2
    assert len(page2) == 2
    assert page1[0]["id"] != page2[0]["id"]


@pytest.mark.asyncio
async def test_missing_authentication(client, setup_data):
    """Test endpoints require authentication."""
    response = client.get("/api/v1/chat/sessions")
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_cross_tenant_session_access_forbidden(client, setup_data):
    """Test cross-tenant session access is forbidden."""
    data = setup_data
    token1 = get_token(data["user1"].id, data["user1"].email)
    token2 = get_token(data["user2"].id, data["user2"].email)
    headers1 = {"Authorization": f"Bearer {token1}"}
    headers2 = {"Authorization": f"Bearer {token2}"}

    create_resp = client.post(
        "/api/v1/chat/sessions",
        json={"title": "T1 Session", "context": "Test"},
        headers=headers1,
    )
    session_id = create_resp.json()["id"]

    response = client.get(f"/api/v1/chat/sessions/{session_id}", headers=headers2)
    assert response.status_code in (403, 404)
