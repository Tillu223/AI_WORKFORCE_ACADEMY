"""Tests for chat service."""

import pytest
from app.models.chat import ChatSession, ChatMessage
from app.services.chat import ChatService
from app.schemas.chat import ChatSessionCreate


@pytest.mark.asyncio
async def test_create_session(test_session):
    """Test creating chat session."""
    service = ChatService(test_session)
    data = ChatSessionCreate(title="Test Session", context="Python")
    session = await service.create_session(
        tenant_id=1, user_id=1, data=data
    )
    assert session.id is not None
    assert session.title == "Test Session"
    assert session.is_active == True


@pytest.mark.asyncio
async def test_add_message(test_session):
    """Test adding message to session."""
    service = ChatService(test_session)
    data = ChatSessionCreate(title="Test", context="Test")
    session = await service.create_session(tenant_id=1, user_id=1, data=data)

    message = await service.add_message(
        session_id=session.id,
        tenant_id=1,
        sender_type="user",
        sender_id=1,
        message_text="Hello",
        tokens_used=1,
    )
    assert message.id is not None
    assert message.sender_type == "user"


@pytest.mark.asyncio
async def test_get_completion(test_session):
    """Test getting AI completion."""
    service = ChatService(test_session)
    data = ChatSessionCreate(title="Test", context="Python Basics")
    session = await service.create_session(tenant_id=1, user_id=1, data=data)

    response, tokens, sources = await service.get_completion(
        session_id=session.id,
        tenant_id=1,
        user_message="How do I learn Python?",
        use_rag=False,
    )
    assert response is not None
    assert tokens > 0
    assert sources is None


@pytest.mark.asyncio
async def test_get_completion_with_rag(test_session):
    """Test getting completion with RAG context."""
    service = ChatService(test_session)
    data = ChatSessionCreate(title="Test", context="Machine Learning")
    session = await service.create_session(tenant_id=1, user_id=1, data=data)

    response, tokens, sources = await service.get_completion(
        session_id=session.id,
        tenant_id=1,
        user_message="Explain neural networks",
        use_rag=True,
    )
    assert response is not None
    assert tokens > 0
    assert sources is not None
    assert len(sources) == 2


@pytest.mark.asyncio
async def test_get_session_history(test_session):
    """Test getting session history."""
    service = ChatService(test_session)
    data = ChatSessionCreate(title="Test", context="Test")
    session = await service.create_session(tenant_id=1, user_id=1, data=data)

    for i in range(3):
        await service.add_message(
            session_id=session.id,
            tenant_id=1,
            sender_type="user",
            sender_id=1,
            message_text=f"Message {i}",
        )

    history = await service.get_session_history(
        session_id=session.id, tenant_id=1
    )
    assert len(history) == 3


@pytest.mark.asyncio
async def test_close_session(test_session):
    """Test closing session."""
    service = ChatService(test_session)
    data = ChatSessionCreate(title="Test", context="Test")
    session = await service.create_session(tenant_id=1, user_id=1, data=data)

    success = await service.close_session(session.id)
    assert success == True

    closed_session = await service.session_repo.get(session.id)
    assert closed_session.is_active == False


@pytest.mark.asyncio
async def test_get_user_sessions(test_session):
    """Test getting user sessions."""
    service = ChatService(test_session)

    for i in range(3):
        data = ChatSessionCreate(title=f"Session {i}", context="Test")
        await service.create_session(tenant_id=1, user_id=1, data=data)

    sessions = await service.get_user_sessions(
        user_id=1, tenant_id=1
    )
    assert len(sessions) == 3


@pytest.mark.asyncio
async def test_get_session_stats(test_session):
    """Test getting session statistics."""
    service = ChatService(test_session)
    data = ChatSessionCreate(title="Test", context="Test")
    session = await service.create_session(tenant_id=1, user_id=1, data=data)

    for i in range(3):
        await service.add_message(
            session_id=session.id,
            tenant_id=1,
            sender_type="user",
            sender_id=1,
            message_text="Test",
            tokens_used=10,
        )

    stats = await service.get_session_stats(tenant_id=1)
    assert stats["total_sessions"] > 0
    assert stats["total_messages"] >= 3
    assert stats["total_tokens_used"] >= 30


@pytest.mark.asyncio
async def test_delete_session(test_session):
    """Test deleting session."""
    service = ChatService(test_session)
    data = ChatSessionCreate(title="Test", context="Test")
    session = await service.create_session(tenant_id=1, user_id=1, data=data)

    success = await service.delete_session(session.id, tenant_id=1)
    assert success == True

    deleted = await service.session_repo.get(session.id)
    assert deleted is None


@pytest.mark.asyncio
async def test_simulate_claude_completion_without_context(test_session):
    """Test simulating Claude response without context."""
    response = ChatService._simulate_claude_completion(
        "conversation", None, None, 0.7
    )
    assert "Thank you" in response
    assert len(response) > 0


@pytest.mark.asyncio
async def test_simulate_claude_completion_with_context(test_session):
    """Test simulating Claude response with context."""
    response = ChatService._simulate_claude_completion(
        "conversation", "Python Learning", None, 0.7
    )
    assert "suggest" in response or "recommend" in response
    assert len(response) > 0


@pytest.mark.asyncio
async def test_simulate_claude_completion_with_rag(test_session):
    """Test simulating Claude response with RAG."""
    rag_context = [
        {"document_id": 1, "content": "Document 1"},
        {"document_id": 2, "content": "Document 2"},
    ]
    response = ChatService._simulate_claude_completion(
        "conversation", "Context", rag_context, 0.7
    )
    assert "document" in response.lower()
    assert len(response) > 0


@pytest.mark.asyncio
async def test_build_rag_context_with_context(test_session):
    """Test building RAG context."""
    rag = ChatService._build_rag_context("Machine Learning")
    assert rag is not None
    assert len(rag) == 2
    assert rag[0]["relevance_score"] == 0.95


@pytest.mark.asyncio
async def test_build_rag_context_without_context(test_session):
    """Test building RAG context without context."""
    rag = ChatService._build_rag_context(None)
    assert rag is None


@pytest.mark.asyncio
async def test_message_count_tracking(test_session):
    """Test message count is tracked correctly."""
    service = ChatService(test_session)
    data = ChatSessionCreate(title="Test", context="Test")
    session = await service.create_session(tenant_id=1, user_id=1, data=data)

    assert session.total_messages == 0

    await service.add_message(
        session_id=session.id,
        tenant_id=1,
        sender_type="user",
        sender_id=1,
        message_text="Message 1",
    )

    updated = await service.session_repo.get(session.id)
    assert updated.total_messages == 1

    await service.add_message(
        session_id=session.id,
        tenant_id=1,
        sender_type="assistant",
        sender_id=None,
        message_text="Response",
    )

    updated = await service.session_repo.get(session.id)
    assert updated.total_messages == 2


@pytest.mark.asyncio
async def test_multi_tenant_isolation(test_session):
    """Test multi-tenant isolation in service."""
    from app.models.organization import Tenant

    # Create tenant 2 for multi-tenant test
    tenant2 = Tenant(
        organization_id=1,
        name="Test Tenant 2",
        slug="test-tenant-2",
        is_active=True,
    )
    test_session.add(tenant2)
    await test_session.flush()
    tenant2_id = tenant2.id

    service = ChatService(test_session)

    t1_data = ChatSessionCreate(title="T1", context="Tenant1")
    t2_data = ChatSessionCreate(title="T2", context="Tenant2")

    t1_session = await service.create_session(tenant_id=1, user_id=1, data=t1_data)
    t2_session = await service.create_session(tenant_id=tenant2_id, user_id=1, data=t2_data)

    t1_sessions = await service.get_user_sessions(user_id=1, tenant_id=1)
    t2_sessions = await service.get_user_sessions(user_id=1, tenant_id=tenant2_id)

    assert len(t1_sessions) == 1
    assert len(t2_sessions) == 1
    assert t1_sessions[0].id == t1_session.id
    assert t2_sessions[0].id == t2_session.id
