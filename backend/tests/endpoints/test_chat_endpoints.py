"""Tests for chat endpoints."""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.pool import StaticPool
from app.main import app
from app.database import Base, get_session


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
    """Create test client with overridden session."""
    app.dependency_overrides[get_session] = lambda: async_session
    return TestClient(app)


def test_create_session(client):
    """Test creating chat session."""
    response = client.post(
        "/api/v1/chat/sessions",
        params={"tenant_id": 1, "user_id": 1},
        json={"title": "Learning", "context": "Python"},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "Learning"
    assert data["is_active"] == True


def test_create_session_missing_tenant_id(client):
    """Test create session without tenant_id."""
    response = client.post(
        "/api/v1/chat/sessions",
        params={"user_id": 1},
        json={"title": "Test", "context": "Test"},
    )
    assert response.status_code == 422


def test_create_session_missing_user_id(client):
    """Test create session without user_id."""
    response = client.post(
        "/api/v1/chat/sessions",
        params={"tenant_id": 1},
        json={"title": "Test", "context": "Test"},
    )
    assert response.status_code == 422


def test_list_user_sessions(client):
    """Test listing user sessions."""
    # Create sessions
    for i in range(2):
        client.post(
            "/api/v1/chat/sessions",
            params={"tenant_id": 1, "user_id": 1},
            json={"title": f"Session {i}", "context": "Test"},
        )

    response = client.get(
        "/api/v1/chat/sessions",
        params={"tenant_id": 1, "user_id": 1},
    )
    assert response.status_code == 200
    data = response.json()
    assert len(data) >= 2


def test_list_sessions_missing_tenant(client):
    """Test list sessions without tenant_id."""
    response = client.get(
        "/api/v1/chat/sessions",
        params={"user_id": 1},
    )
    assert response.status_code == 422


def test_get_session(client):
    """Test getting single session."""
    # Create session
    create_resp = client.post(
        "/api/v1/chat/sessions",
        params={"tenant_id": 1, "user_id": 1},
        json={"title": "Test", "context": "Test"},
    )
    session_id = create_resp.json()["id"]

    response = client.get(f"/api/v1/chat/sessions/{session_id}")
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == session_id


def test_get_session_not_found(client):
    """Test getting nonexistent session."""
    response = client.get("/api/v1/chat/sessions/9999")
    assert response.status_code == 404


def test_send_message(client):
    """Test sending message to session."""
    # Create session
    create_resp = client.post(
        "/api/v1/chat/sessions",
        params={"tenant_id": 1, "user_id": 1},
        json={"title": "Test", "context": "Python"},
    )
    session_id = create_resp.json()["id"]

    # Send message
    response = client.post(
        f"/api/v1/chat/sessions/{session_id}/messages",
        params={"tenant_id": 1},
        json={"message": "How to learn Python?", "use_rag": False},
    )
    assert response.status_code == 200
    data = response.json()
    assert "assistant_message" in data
    assert data["session_id"] == session_id


def test_send_message_missing_tenant(client):
    """Test send message without tenant_id."""
    # Create session
    create_resp = client.post(
        "/api/v1/chat/sessions",
        params={"tenant_id": 1, "user_id": 1},
        json={"title": "Test", "context": "Test"},
    )
    session_id = create_resp.json()["id"]

    response = client.post(
        f"/api/v1/chat/sessions/{session_id}/messages",
        json={"message": "Test", "use_rag": False},
    )
    assert response.status_code == 422


def test_send_message_nonexistent_session(client):
    """Test sending to nonexistent session."""
    response = client.post(
        "/api/v1/chat/sessions/9999/messages",
        params={"tenant_id": 1},
        json={"message": "Test", "use_rag": False},
    )
    assert response.status_code == 404


def test_send_message_with_rag(client):
    """Test sending message with RAG."""
    # Create session with context
    create_resp = client.post(
        "/api/v1/chat/sessions",
        params={"tenant_id": 1, "user_id": 1},
        json={"title": "Test", "context": "Machine Learning"},
    )
    session_id = create_resp.json()["id"]

    # Send message with RAG
    response = client.post(
        f"/api/v1/chat/sessions/{session_id}/messages",
        params={"tenant_id": 1},
        json={"message": "Explain neural networks", "use_rag": True},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["source_documents"] is not None


def test_close_session(client):
    """Test closing session."""
    # Create session
    create_resp = client.post(
        "/api/v1/chat/sessions",
        params={"tenant_id": 1, "user_id": 1},
        json={"title": "Test", "context": "Test"},
    )
    session_id = create_resp.json()["id"]

    # Close session
    response = client.delete(
        f"/api/v1/chat/sessions/{session_id}",
        params={"tenant_id": 1},
    )
    assert response.status_code == 200


def test_close_session_missing_tenant(client):
    """Test close without tenant_id."""
    # Create session
    create_resp = client.post(
        "/api/v1/chat/sessions",
        params={"tenant_id": 1, "user_id": 1},
        json={"title": "Test", "context": "Test"},
    )
    session_id = create_resp.json()["id"]

    response = client.delete(f"/api/v1/chat/sessions/{session_id}")
    assert response.status_code == 422


def test_close_nonexistent_session(client):
    """Test closing nonexistent session."""
    response = client.delete(
        "/api/v1/chat/sessions/9999",
        params={"tenant_id": 1},
    )
    assert response.status_code == 404


def test_get_stats(client):
    """Test getting chat statistics."""
    # Create session and message
    create_resp = client.post(
        "/api/v1/chat/sessions",
        params={"tenant_id": 1, "user_id": 1},
        json={"title": "Test", "context": "Test"},
    )
    session_id = create_resp.json()["id"]

    # Send message
    client.post(
        f"/api/v1/chat/sessions/{session_id}/messages",
        params={"tenant_id": 1},
        json={"message": "Test", "use_rag": False},
    )

    # Get stats
    response = client.get(
        "/api/v1/chat/stats",
        params={"tenant_id": 1},
    )
    assert response.status_code == 200
    data = response.json()
    assert "total_sessions" in data
    assert "total_messages" in data
    assert "total_tokens_used" in data


def test_get_stats_missing_tenant(client):
    """Test get stats without tenant_id."""
    response = client.get("/api/v1/chat/stats")
    assert response.status_code == 422


def test_multi_tenant_isolation(client):
    """Test multi-tenant isolation."""
    # Create sessions for different tenants
    t1_resp = client.post(
        "/api/v1/chat/sessions",
        params={"tenant_id": 1, "user_id": 1},
        json={"title": "T1", "context": "Test"},
    )
    t2_resp = client.post(
        "/api/v1/chat/sessions",
        params={"tenant_id": 2, "user_id": 1},
        json={"title": "T2", "context": "Test"},
    )

    t1_id = t1_resp.json()["id"]
    t2_id = t2_resp.json()["id"]

    # List sessions for each tenant
    t1_sessions = client.get(
        "/api/v1/chat/sessions",
        params={"tenant_id": 1, "user_id": 1},
    ).json()

    t2_sessions = client.get(
        "/api/v1/chat/sessions",
        params={"tenant_id": 2, "user_id": 1},
    ).json()

    # Verify isolation
    t1_ids = [s["id"] for s in t1_sessions]
    t2_ids = [s["id"] for s in t2_sessions]

    assert t1_id in t1_ids
    assert t1_id not in t2_ids
    assert t2_id in t2_ids
    assert t2_id not in t1_ids


def test_session_pagination(client):
    """Test pagination of sessions."""
    # Create 5 sessions
    for i in range(5):
        client.post(
            "/api/v1/chat/sessions",
            params={"tenant_id": 1, "user_id": 1},
            json={"title": f"Session {i}", "context": "Test"},
        )

    # Get page 1
    page1 = client.get(
        "/api/v1/chat/sessions",
        params={"tenant_id": 1, "user_id": 1, "skip": 0, "limit": 2},
    ).json()

    # Get page 2
    page2 = client.get(
        "/api/v1/chat/sessions",
        params={"tenant_id": 1, "user_id": 1, "skip": 2, "limit": 2},
    ).json()

    assert len(page1) == 2
    assert len(page2) == 2
    assert page1[0]["id"] != page2[0]["id"]
