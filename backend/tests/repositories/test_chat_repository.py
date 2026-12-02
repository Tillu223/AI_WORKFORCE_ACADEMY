"""Tests for chat repositories."""

import pytest
from datetime import datetime
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.pool import StaticPool
from app.database import Base
from app.models.chat import ChatSession, ChatMessage
from app.repositories.chat import ChatSessionRepository, ChatMessageRepository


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


@pytest.mark.asyncio
async def test_create_session(async_session):
    """Test creating chat session."""
    repo = ChatSessionRepository(async_session)
    session = ChatSession(
        tenant_id=1,
        user_id=1,
        title="Learning Session",
        context="Python Basics",
        is_active=True,
    )
    result = await repo.create(session)
    assert result.id is not None
    assert result.title == "Learning Session"
    assert result.total_messages == 0


@pytest.mark.asyncio
async def test_get_session(async_session):
    """Test getting session."""
    repo = ChatSessionRepository(async_session)
    session = ChatSession(
        tenant_id=1, user_id=1, title="Test", context="Test", is_active=True
    )
    created = await repo.create(session)
    result = await repo.get(created.id)
    assert result.id == created.id


@pytest.mark.asyncio
async def test_get_by_user(async_session):
    """Test getting sessions by user."""
    repo = ChatSessionRepository(async_session)

    for i in range(3):
        session = ChatSession(
            tenant_id=1,
            user_id=1,
            title=f"Session {i}",
            context="Test",
            is_active=True,
        )
        await repo.create(session)

    result = await repo.get_by_user(user_id=1, tenant_id=1)
    assert len(result) == 3


@pytest.mark.asyncio
async def test_get_active_sessions(async_session):
    """Test getting active sessions."""
    repo = ChatSessionRepository(async_session)

    active = ChatSession(
        tenant_id=1, user_id=1, title="Active", context="Test", is_active=True
    )
    inactive = ChatSession(
        tenant_id=1, user_id=1, title="Inactive", context="Test", is_active=False
    )
    await repo.create(active)
    await repo.create(inactive)

    result = await repo.get_active_sessions(tenant_id=1)
    assert len(result) == 1
    assert result[0].is_active == True


@pytest.mark.asyncio
async def test_close_session(async_session):
    """Test closing session."""
    repo = ChatSessionRepository(async_session)
    session = ChatSession(
        tenant_id=1, user_id=1, title="Test", context="Test", is_active=True
    )
    created = await repo.create(session)

    success = await repo.close_session(created.id)
    assert success == True

    updated = await repo.get(created.id)
    assert updated.is_active == False


@pytest.mark.asyncio
async def test_update_message_count(async_session):
    """Test updating message count."""
    repo = ChatSessionRepository(async_session)
    session = ChatSession(
        tenant_id=1, user_id=1, title="Test", context="Test", total_messages=0
    )
    created = await repo.create(session)

    await repo.update_message_count(created.id, 5)
    updated = await repo.get(created.id)
    assert updated.total_messages == 5


@pytest.mark.asyncio
async def test_create_message(async_session):
    """Test creating message."""
    repo = ChatMessageRepository(async_session)
    message = ChatMessage(
        session_id=1,
        tenant_id=1,
        sender_type="user",
        message_text="Hello",
        tokens_used=1,
    )
    result = await repo.create(message)
    assert result.id is not None
    assert result.sender_type == "user"


@pytest.mark.asyncio
async def test_get_by_session(async_session):
    """Test getting messages by session."""
    repo = ChatMessageRepository(async_session)

    for i in range(3):
        message = ChatMessage(
            session_id=1,
            tenant_id=1,
            sender_type="user" if i % 2 == 0 else "assistant",
            message_text=f"Message {i}",
            tokens_used=2,
        )
        await repo.create(message)

    result = await repo.get_by_session(session_id=1)
    assert len(result) == 3


@pytest.mark.asyncio
async def test_get_by_user(async_session):
    """Test getting messages by user."""
    repo = ChatMessageRepository(async_session)

    for i in range(3):
        message = ChatMessage(
            session_id=1,
            tenant_id=1,
            sender_type="user",
            sender_id=1,
            message_text=f"Message {i}",
            tokens_used=2,
        )
        await repo.create(message)

    result = await repo.get_by_user(user_id=1, tenant_id=1)
    assert len(result) == 3


@pytest.mark.asyncio
async def test_get_message_count(async_session):
    """Test message count."""
    repo = ChatMessageRepository(async_session)

    for i in range(5):
        message = ChatMessage(
            session_id=1,
            tenant_id=1,
            sender_type="user",
            message_text=f"Message {i}",
            tokens_used=1,
        )
        await repo.create(message)

    count = await repo.get_message_count(session_id=1)
    assert count == 5


@pytest.mark.asyncio
async def test_get_total_tokens(async_session):
    """Test total tokens calculation."""
    repo = ChatMessageRepository(async_session)

    for i in range(3):
        message = ChatMessage(
            session_id=1,
            tenant_id=1,
            sender_type="user",
            message_text=f"Message {i}",
            tokens_used=10 + i,
        )
        await repo.create(message)

    total = await repo.get_total_tokens(session_id=1)
    assert total == 30 + 3  # 10+11+12


@pytest.mark.asyncio
async def test_delete_by_session(async_session):
    """Test deleting messages by session."""
    repo = ChatMessageRepository(async_session)

    for i in range(3):
        message = ChatMessage(
            session_id=1,
            tenant_id=1,
            sender_type="user",
            message_text=f"Message {i}",
            tokens_used=1,
        )
        await repo.create(message)

    deleted = await repo.delete_by_session(session_id=1)
    assert deleted == 3

    result = await repo.get_by_session(session_id=1)
    assert len(result) == 0


@pytest.mark.asyncio
async def test_get_by_sender_type(async_session):
    """Test getting messages by sender type."""
    repo = ChatMessageRepository(async_session)

    for i in range(3):
        sender = "user" if i % 2 == 0 else "assistant"
        message = ChatMessage(
            session_id=1,
            tenant_id=1,
            sender_type=sender,
            message_text=f"Message {i}",
            tokens_used=1,
        )
        await repo.create(message)

    user_messages = await repo.get_by_sender_type(session_id=1, sender_type="user")
    assistant_messages = await repo.get_by_sender_type(
        session_id=1, sender_type="assistant"
    )

    assert len(user_messages) == 2
    assert len(assistant_messages) == 1


@pytest.mark.asyncio
async def test_get_session_stats(async_session):
    """Test getting session stats."""
    repo = ChatMessageRepository(async_session)

    for i in range(5):
        message = ChatMessage(
            session_id=1,
            tenant_id=1,
            sender_type="user",
            message_text=f"Message {i}",
            tokens_used=10,
        )
        await repo.create(message)

    stats = await repo.get_session_stats(tenant_id=1)
    assert stats["total_messages"] == 5
    assert stats["total_tokens"] == 50


@pytest.mark.asyncio
async def test_multi_tenant_isolation(async_session):
    """Test multi-tenant isolation."""
    repo = ChatSessionRepository(async_session)

    t1_session = ChatSession(
        tenant_id=1, user_id=1, title="T1", context="Test", is_active=True
    )
    t2_session = ChatSession(
        tenant_id=2, user_id=1, title="T2", context="Test", is_active=True
    )
    await repo.create(t1_session)
    await repo.create(t2_session)

    t1_result = await repo.get_by_user(user_id=1, tenant_id=1)
    t2_result = await repo.get_by_user(user_id=1, tenant_id=2)

    assert len(t1_result) == 1
    assert len(t2_result) == 1


@pytest.mark.asyncio
async def test_pagination(async_session):
    """Test pagination."""
    repo = ChatSessionRepository(async_session)

    for i in range(5):
        session = ChatSession(
            tenant_id=1,
            user_id=1,
            title=f"Session {i}",
            context="Test",
            is_active=True,
        )
        await repo.create(session)

    page1 = await repo.get_by_user(user_id=1, tenant_id=1, skip=0, limit=2)
    page2 = await repo.get_by_user(user_id=1, tenant_id=1, skip=2, limit=2)

    assert len(page1) == 2
    assert len(page2) == 2
