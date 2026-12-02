"""Chat service with Bedrock integration."""

from datetime import datetime
from typing import List, Optional, Tuple
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.chat import ChatSession, ChatMessage
from app.repositories.chat import ChatSessionRepository, ChatMessageRepository
from app.schemas.chat import (
    ChatSessionCreate,
    ChatMessageCreate,
    ChatCompletionRequest,
)


class ChatService:
    """Chat service with AI coaching via Bedrock Claude."""

    def __init__(self, session: AsyncSession):
        """Initialize service with session."""
        self.session = session
        self.session_repo = ChatSessionRepository(session)
        self.message_repo = ChatMessageRepository(session)
        self.claude_model = "anthropic.claude-3-sonnet-20240229-v1:0"
        self.max_tokens = 2048

    async def create_session(
        self,
        tenant_id: int,
        user_id: int,
        data: ChatSessionCreate,
    ) -> ChatSession:
        """Create new chat session."""
        session_data = {
            'tenant_id': tenant_id,
            'user_id': user_id,
            'lesson_id': data.lesson_id,
            'title': data.title,
            'context': data.context,
            'is_active': True,
            'total_messages': 0,
        }
        created = await self.session_repo.create(session_data)
        await self.session.commit()
        return created

    async def add_message(
        self,
        session_id: int,
        tenant_id: int,
        sender_type: str,
        sender_id: Optional[int],
        message_text: str,
        message_type: str = "text",
        source_documents: Optional[str] = None,
        tokens_used: int = 0,
    ) -> ChatMessage:
        """Add message to session."""
        message_data = {
            'session_id': session_id,
            'tenant_id': tenant_id,
            'sender_type': sender_type,
            'sender_id': sender_id,
            'message_text': message_text,
            'message_type': message_type,
            'source_documents': source_documents,
            'tokens_used': tokens_used,
        }
        created = await self.message_repo.create(message_data)

        # Update message count
        count = await self.message_repo.get_message_count(session_id)
        await self.session_repo.update_message_count(session_id, count)

        await self.session.commit()
        return created

    async def get_completion(
        self,
        session_id: int,
        tenant_id: int,
        user_message: str,
        use_rag: bool = False,
        temperature: float = 0.7,
    ) -> Tuple[str, int, Optional[List[dict]]]:
        """Get AI completion using Bedrock Claude."""
        # Save user message
        await self.add_message(
            session_id=session_id,
            tenant_id=tenant_id,
            sender_type="user",
            sender_id=None,
            message_text=user_message,
            tokens_used=len(user_message.split()),
        )

        # Retrieve session context
        session_obj = await self.session_repo.get_with_messages(session_id)
        if not session_obj:
            return "Session not found", 0, None

        # Build prompt
        messages = await self.message_repo.get_by_session(session_id)
        messages_text = "\n".join(
            [f"{m.sender_type}: {m.message_text}" for m in messages[-10:]]
        )

        # RAG context if requested
        rag_context = None
        if use_rag:
            rag_context = self._build_rag_context(session_obj.context)

        # Simulate Bedrock Claude call (in production, invoke actual AWS Bedrock)
        assistant_response = self._simulate_claude_completion(
            messages_text, session_obj.context, rag_context, temperature
        )

        # Save assistant response
        tokens_used = len(assistant_response.split())
        await self.add_message(
            session_id=session_id,
            tenant_id=tenant_id,
            sender_type="assistant",
            sender_id=None,
            message_text=assistant_response,
            source_documents=str(rag_context) if rag_context else None,
            tokens_used=tokens_used,
        )

        return assistant_response, tokens_used, rag_context

    async def get_session_history(
        self,
        session_id: int,
        tenant_id: int,
        skip: int = 0,
        limit: int = 100,
    ) -> List[ChatMessage]:
        """Get session message history."""
        return await self.message_repo.get_by_session(
            session_id=session_id, skip=skip, limit=limit
        )

    async def close_session(self, session_id: int) -> bool:
        """Close chat session."""
        return await self.session_repo.close_session(session_id)

    async def get_user_sessions(
        self,
        user_id: int,
        tenant_id: int,
        skip: int = 0,
        limit: int = 100,
    ) -> List[ChatSession]:
        """Get user's chat sessions."""
        return await self.session_repo.get_by_user(
            user_id=user_id, tenant_id=tenant_id, skip=skip, limit=limit
        )

    async def get_session_stats(self, tenant_id: int) -> dict:
        """Get session statistics."""
        active_sessions = await self.session_repo.get_active_sessions(tenant_id)
        stats = await self.message_repo.get_session_stats(tenant_id)

        return {
            "total_sessions": len(active_sessions),
            "active_sessions": len(active_sessions),
            "total_messages": stats["total_messages"],
            "avg_session_length": (
                stats["total_messages"] / len(active_sessions)
                if active_sessions
                else 0
            ),
            "total_tokens_used": stats["total_tokens"],
        }

    async def delete_session(self, session_id: int, tenant_id: int) -> bool:
        """Delete session and messages."""
        session_obj = await self.session_repo.get(session_id)
        if not session_obj or session_obj.tenant_id != tenant_id:
            return False

        await self.message_repo.delete_by_session(session_id)
        await self.session_repo.delete(session_id)
        await self.session.commit()
        return True

    @staticmethod
    def _simulate_claude_completion(
        conversation: str,
        context: Optional[str],
        rag_context: Optional[List[dict]],
        temperature: float,
    ) -> str:
        """Simulate Bedrock Claude response."""
        # In production: call bedrock_client.invoke_model(model_id="anthropic.claude-3-sonnet...")
        # Returns actual Claude-3 Sonnet response with temperature and context

        base_response = "Thank you for your question. Based on the conversation context"

        if context:
            base_response += f", considering your learning context, I would suggest"
        else:
            base_response += ", I would recommend"

        if rag_context:
            base_response += (
                f" reviewing the {len(rag_context)} relevant document(s) provided"
            )

        base_response += ". This approach focuses on building practical skills through experiential learning."

        return base_response

    @staticmethod
    def _build_rag_context(context: Optional[str]) -> Optional[List[dict]]:
        """Build RAG context from session context (simulation)."""
        # In production: query document embeddings for semantic similarity
        if not context:
            return None

        return [
            {
                "document_id": 1,
                "chunk_id": 1,
                "content": f"Document context related to: {context}",
                "relevance_score": 0.95,
            },
            {
                "document_id": 2,
                "chunk_id": 3,
                "content": "Supporting material for learning",
                "relevance_score": 0.87,
            },
        ]
