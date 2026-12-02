"""Tests for chat repositories."""

import pytest
from datetime import datetime
from sqlalchemy import delete
from app.models.chat import ChatSession, ChatMessage
from app.models.organization import Tenant
from app.repositories.chat import ChatSessionRepository, ChatMessageRepository


@pytest.fixture
async def clean_chat(test_session):
    """Clear chat data before test and create necessary hierarchy."""
    await test_session.execute(delete(ChatMessage))
    await test_session.execute(delete(ChatSession))
    await test_session.commit()

    # Reuse tenant 1 from conftest (ID=1), create tenant 2 for multi-tenant tests
    tenant_id = 1
    user_id = 1

    # Create tenant 2
    tenant2 = Tenant(
        organization_id=1,
        name="Test Tenant 2",
        slug="test-tenant-2",
        is_active=True,
    )
    test_session.add(tenant2)
    await test_session.flush()
    tenant2_id = tenant2.id

    # Create a session for message tests
    session = ChatSession(
        tenant_id=tenant_id,
        user_id=user_id,
        title="Test Session",
        context="Test",
        is_active=True,
        total_messages=0,
    )
    test_session.add(session)
    await test_session.commit()

    # Return context with generated IDs for tests to use
    return {
        "session": test_session,
        "tenant1_id": tenant_id,
        "tenant2_id": tenant2_id,
        "chat_session_id": session.id,
        "user_id": user_id,
    }


@pytest.mark.asyncio
async def test_create_session(clean_chat):
    """Test creating chat session."""
    ctx = clean_chat
    repo = ChatSessionRepository(ctx["session"])
    session_dict = {
        'tenant_id': ctx["tenant1_id"],
        'user_id': ctx["user_id"],
        'title': "Learning Session",
        'context': "Python Basics",
        'is_active': True,
    }
    result = await repo.create(session_dict)
    assert result.id is not None
    assert result.title == "Learning Session"
    assert result.total_messages == 0


@pytest.mark.asyncio
async def test_get_session(clean_chat):
    """Test getting session."""
    ctx = clean_chat
    repo = ChatSessionRepository(ctx["session"])
    session_dict = {
        'tenant_id': ctx["tenant1_id"], 'user_id': ctx["user_id"], 'title': "Test", 'context': "Test", 'is_active': True
    }
    created = await repo.create(session_dict)
    result = await repo.get(created.id)
    assert result.id == created.id


@pytest.mark.asyncio
async def test_get_by_user(clean_chat):
    """Test getting sessions by user."""
    ctx = clean_chat
    repo = ChatSessionRepository(ctx["session"])

    for i in range(3):
        session_dict = {
            'tenant_id': ctx["tenant1_id"],
            'user_id': ctx["user_id"],
            'title': f"Session {i}",
            'context': "Test",
            'is_active': True,
        }
        await repo.create(session_dict)

    # Fixture creates 1 session + we created 3 = 4 total
    result = await repo.get_by_user(user_id=ctx["user_id"], tenant_id=ctx["tenant1_id"])
    assert len(result) == 4


@pytest.mark.asyncio
async def test_get_active_sessions(clean_chat):
    """Test getting active sessions."""
    ctx = clean_chat
    repo = ChatSessionRepository(ctx["session"])

    active_dict = {
        'tenant_id': ctx["tenant1_id"], 'user_id': ctx["user_id"], 'title': "Active", 'context': "Test", 'is_active': True
    }
    inactive_dict = {
        'tenant_id': ctx["tenant1_id"], 'user_id': ctx["user_id"], 'title': "Inactive", 'context': "Test", 'is_active': False
    }
    await repo.create(active_dict)
    await repo.create(inactive_dict)

    # Fixture creates 1 active + we created 1 active + 1 inactive = 2 active
    result = await repo.get_active_sessions(tenant_id=ctx["tenant1_id"])
    assert len(result) == 2
    assert all(s.is_active == True for s in result)


@pytest.mark.asyncio
async def test_close_session(clean_chat):
    """Test closing session."""
    ctx = clean_chat
    repo = ChatSessionRepository(ctx["session"])
    session_dict = {
        'tenant_id': ctx["tenant1_id"], 'user_id': ctx["user_id"], 'title': "Test", 'context': "Test", 'is_active': True
    }
    created = await repo.create(session_dict)

    success = await repo.close_session(created.id)
    assert success == True

    updated = await repo.get(created.id)
    assert updated.is_active == False


@pytest.mark.asyncio
async def test_update_message_count(clean_chat):
    """Test updating message count."""
    ctx = clean_chat
    repo = ChatSessionRepository(ctx["session"])
    session_dict = {
        'tenant_id': ctx["tenant1_id"], 'user_id': ctx["user_id"], 'title': "Test", 'context': "Test", 'total_messages': 0
    }
    created = await repo.create(session_dict)

    await repo.update_message_count(created.id, 5)
    updated = await repo.get(created.id)
    assert updated.total_messages == 5


@pytest.mark.asyncio
async def test_create_message(clean_chat):
    """Test creating message."""
    ctx = clean_chat
    repo = ChatMessageRepository(ctx["session"])
    message_dict = {
        'session_id': ctx["chat_session_id"],
        'tenant_id': ctx["tenant1_id"],
        'sender_type': "user",
        'message_text': "Hello",
        'tokens_used': 1,
    }
    result = await repo.create(message_dict)
    assert result.id is not None
    assert result.sender_type == "user"


@pytest.mark.asyncio
async def test_get_by_session(clean_chat):
    """Test getting messages by session."""
    ctx = clean_chat
    repo = ChatMessageRepository(ctx["session"])

    for i in range(3):
        message_dict = {
            'session_id': ctx["chat_session_id"],
            'tenant_id': ctx["tenant1_id"],
            'sender_type': "user" if i % 2 == 0 else "assistant",
            'message_text': f"Message {i}",
            'tokens_used': 2,
        }
        await repo.create(message_dict)

    result = await repo.get_by_session(session_id=ctx["chat_session_id"])
    assert len(result) == 3


@pytest.mark.asyncio
async def test_get_messages_by_user(clean_chat):
    """Test getting messages by user."""
    ctx = clean_chat
    repo = ChatMessageRepository(ctx["session"])

    for i in range(3):
        message_dict = {
            'session_id': ctx["chat_session_id"],
            'tenant_id': ctx["tenant1_id"],
            'sender_type': "user",
            'sender_id': ctx["user_id"],
            'message_text': f"Message {i}",
            'tokens_used': 2,
        }
        await repo.create(message_dict)

    result = await repo.get_by_user(user_id=ctx["user_id"], tenant_id=ctx["tenant1_id"])
    assert len(result) == 3


@pytest.mark.asyncio
async def test_get_message_count(clean_chat):
    """Test message count."""
    ctx = clean_chat
    repo = ChatMessageRepository(ctx["session"])

    for i in range(5):
        message_dict = {
            'session_id': ctx["chat_session_id"],
            'tenant_id': ctx["tenant1_id"],
            'sender_type': "user",
            'message_text': f"Message {i}",
            'tokens_used': 1,
        }
        await repo.create(message_dict)

    count = await repo.get_message_count(session_id=ctx["chat_session_id"])
    assert count == 5


@pytest.mark.asyncio
async def test_get_total_tokens(clean_chat):
    """Test total tokens calculation."""
    ctx = clean_chat
    repo = ChatMessageRepository(ctx["session"])

    for i in range(3):
        message_dict = {
            'session_id': ctx["chat_session_id"],
            'tenant_id': ctx["tenant1_id"],
            'sender_type': "user",
            'message_text': f"Message {i}",
            'tokens_used': 10 + i,
        }
        await repo.create(message_dict)

    total = await repo.get_total_tokens(session_id=ctx["chat_session_id"])
    assert total == 33  # 10+11+12


@pytest.mark.asyncio
async def test_delete_by_session(clean_chat):
    """Test deleting messages by session."""
    ctx = clean_chat
    repo = ChatMessageRepository(ctx["session"])

    for i in range(3):
        message_dict = {
            'session_id': ctx["chat_session_id"],
            'tenant_id': ctx["tenant1_id"],
            'sender_type': "user",
            'message_text': f"Message {i}",
            'tokens_used': 1,
        }
        await repo.create(message_dict)

    deleted = await repo.delete_by_session(session_id=ctx["chat_session_id"])
    assert deleted == 3

    result = await repo.get_by_session(session_id=ctx["chat_session_id"])
    assert len(result) == 0


@pytest.mark.asyncio
async def test_get_by_sender_type(clean_chat):
    """Test getting messages by sender type."""
    ctx = clean_chat
    repo = ChatMessageRepository(ctx["session"])

    for i in range(3):
        sender = "user" if i % 2 == 0 else "assistant"
        message_dict = {
            'session_id': ctx["chat_session_id"],
            'tenant_id': ctx["tenant1_id"],
            'sender_type': sender,
            'message_text': f"Message {i}",
            'tokens_used': 1,
        }
        await repo.create(message_dict)

    user_messages = await repo.get_by_sender_type(session_id=ctx["chat_session_id"], sender_type="user")
    assistant_messages = await repo.get_by_sender_type(
        session_id=ctx["chat_session_id"], sender_type="assistant"
    )

    assert len(user_messages) == 2
    assert len(assistant_messages) == 1


@pytest.mark.asyncio
async def test_get_session_stats(clean_chat):
    """Test getting session stats."""
    ctx = clean_chat
    repo = ChatMessageRepository(ctx["session"])

    for i in range(5):
        message_dict = {
            'session_id': ctx["chat_session_id"],
            'tenant_id': ctx["tenant1_id"],
            'sender_type': "user",
            'message_text': f"Message {i}",
            'tokens_used': 10,
        }
        await repo.create(message_dict)

    stats = await repo.get_session_stats(tenant_id=ctx["tenant1_id"])
    assert stats["total_messages"] == 5
    assert stats["total_tokens"] == 50


@pytest.mark.asyncio
async def test_multi_tenant_isolation(clean_chat):
    """Test multi-tenant isolation."""
    ctx = clean_chat
    repo = ChatSessionRepository(ctx["session"])

    # Create session for tenant 1 (fixture already created one)
    t1_dict = {
        'tenant_id': ctx["tenant1_id"], 'user_id': ctx["user_id"], 'title': "T1", 'context': "Test", 'is_active': True
    }
    # Create session for tenant 2
    t2_dict = {
        'tenant_id': ctx["tenant2_id"], 'user_id': ctx["user_id"], 'title': "T2", 'context': "Test", 'is_active': True
    }
    await repo.create(t1_dict)
    await repo.create(t2_dict)

    # Fixture creates 1 for tenant 1 + we created 1 more = 2 for tenant 1
    t1_result = await repo.get_by_user(user_id=ctx["user_id"], tenant_id=ctx["tenant1_id"])
    t2_result = await repo.get_by_user(user_id=ctx["user_id"], tenant_id=ctx["tenant2_id"])

    assert len(t1_result) == 2
    assert len(t2_result) == 1


@pytest.mark.asyncio
async def test_pagination(clean_chat):
    """Test pagination."""
    ctx = clean_chat
    repo = ChatSessionRepository(ctx["session"])

    for i in range(5):
        session_dict = {
            'tenant_id': ctx["tenant1_id"],
            'user_id': ctx["user_id"],
            'title': f"Session {i}",
            'context': "Test",
            'is_active': True,
        }
        await repo.create(session_dict)

    # Fixture creates 1 + we created 5 = 6 total
    page1 = await repo.get_by_user(user_id=ctx["user_id"], tenant_id=ctx["tenant1_id"], skip=0, limit=2)
    page2 = await repo.get_by_user(user_id=ctx["user_id"], tenant_id=ctx["tenant1_id"], skip=2, limit=2)

    assert len(page1) == 2
    assert len(page2) == 2
