"""Chat repositories."""

from typing import Optional, List
from sqlalchemy import func, select
from sqlalchemy.orm import joinedload
from app.models.chat import ChatSession, ChatMessage
from app.repositories.base import BaseRepository


class ChatSessionRepository(BaseRepository[ChatSession]):
    """Chat session repository."""

    def __init__(self, session):
        """Initialize with ChatSession model."""
        super().__init__(session, ChatSession)

    async def get_by_user(
        self, user_id: int, tenant_id: int, skip: int = 0, limit: int = 100
    ) -> List[ChatSession]:
        """Get sessions by user."""
        query = (
            select(self.model)
            .where((self.model.user_id == user_id) & (self.model.tenant_id == tenant_id))
            .offset(skip)
            .limit(limit)
            .order_by(self.model.created_at.desc())
        )
        result = await self.session.execute(query)
        return result.scalars().all()

    async def get_active_sessions(
        self, tenant_id: int
    ) -> List[ChatSession]:
        """Get active sessions for tenant."""
        query = select(self.model).where(
            (self.model.tenant_id == tenant_id)
            & (self.model.is_active == True)
        )
        result = await self.session.execute(query)
        return result.scalars().all()

    async def get_with_messages(self, session_id: int) -> Optional[ChatSession]:
        """Get session with messages eager loaded."""
        query = (
            select(self.model)
            .where(self.model.id == session_id)
            .options(joinedload(self.model.messages))
        )
        result = await self.session.execute(query)
        return result.unique().scalar_one_or_none()

    async def close_session(self, session_id: int) -> bool:
        """Close a session."""
        session_obj = await self.get(session_id)
        if not session_obj:
            return False
        session_obj.is_active = False
        await self.session.commit()
        return True

    async def update_message_count(self, session_id: int, count: int) -> bool:
        """Update total message count."""
        session_obj = await self.get(session_id)
        if not session_obj:
            return False
        session_obj.total_messages = count
        await self.session.commit()
        return True


class ChatMessageRepository(BaseRepository[ChatMessage]):
    """Chat message repository."""

    def __init__(self, session):
        """Initialize with ChatMessage model."""
        super().__init__(session, ChatMessage)

    async def get_by_session(
        self, session_id: int, skip: int = 0, limit: int = 100
    ) -> List[ChatMessage]:
        """Get messages by session."""
        query = (
            select(self.model)
            .where(self.model.session_id == session_id)
            .offset(skip)
            .limit(limit)
            .order_by(self.model.created_at.asc())
        )
        result = await self.session.execute(query)
        return result.scalars().all()

    async def get_by_user(
        self, user_id: int, tenant_id: int, skip: int = 0, limit: int = 100
    ) -> List[ChatMessage]:
        """Get messages by user."""
        query = (
            select(self.model)
            .where(
                (self.model.sender_id == user_id)
                & (self.model.tenant_id == tenant_id)
            )
            .offset(skip)
            .limit(limit)
            .order_by(self.model.created_at.desc())
        )
        result = await self.session.execute(query)
        return result.scalars().all()

    async def get_message_count(self, session_id: int) -> int:
        """Get total messages in session."""
        query = select(func.count(self.model.id)).where(
            self.model.session_id == session_id
        )
        result = await self.session.execute(query)
        return result.scalar() or 0

    async def get_total_tokens(self, session_id: int) -> int:
        """Get total tokens used in session."""
        query = select(func.sum(self.model.tokens_used)).where(
            self.model.session_id == session_id
        )
        result = await self.session.execute(query)
        return result.scalar() or 0

    async def delete_by_session(self, session_id: int) -> int:
        """Delete all messages in session."""
        query = select(self.model).where(self.model.session_id == session_id)
        result = await self.session.execute(query)
        messages = result.scalars().all()
        for message in messages:
            await self.session.delete(message)
        return len(messages)

    async def get_by_sender_type(
        self, session_id: int, sender_type: str
    ) -> List[ChatMessage]:
        """Get messages by sender type."""
        query = select(self.model).where(
            (self.model.session_id == session_id)
            & (self.model.sender_type == sender_type)
        )
        result = await self.session.execute(query)
        return result.scalars().all()

    async def get_session_stats(self, tenant_id: int) -> dict:
        """Get session statistics for tenant."""
        # Total messages
        total_messages_query = select(func.count(self.model.id)).where(
            self.model.tenant_id == tenant_id
        )
        total_messages = await self.session.execute(total_messages_query)
        total_messages_count = total_messages.scalar() or 0

        # Total tokens
        tokens_query = select(func.sum(self.model.tokens_used)).where(
            self.model.tenant_id == tenant_id
        )
        tokens_result = await self.session.execute(tokens_query)
        total_tokens = tokens_result.scalar() or 0

        return {
            "total_messages": total_messages_count,
            "total_tokens": total_tokens,
        }
