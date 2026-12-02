"""Chat schemas."""

from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, ConfigDict


class ChatSessionBase(BaseModel):
    """Base chat session schema."""

    title: str
    context: Optional[str] = None
    is_active: bool = True


class ChatSessionCreate(ChatSessionBase):
    """Create chat session schema."""

    lesson_id: Optional[int] = None


class ChatSessionResponse(ChatSessionBase):
    """Chat session response schema."""

    id: int
    user_id: int
    lesson_id: Optional[int] = None
    total_messages: int = 0
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ChatMessageBase(BaseModel):
    """Base chat message schema."""

    message_text: str
    message_type: str = "text"


class ChatMessageCreate(ChatMessageBase):
    """Create chat message schema."""

    sender_type: str
    sender_id: Optional[int] = None


class ChatMessageResponse(ChatMessageBase):
    """Chat message response schema."""

    id: int
    session_id: int
    sender_type: str
    sender_id: Optional[int] = None
    source_documents: Optional[str] = None
    tokens_used: int = 0
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ChatSessionDetailResponse(ChatSessionResponse):
    """Chat session with messages."""

    messages: List[ChatMessageResponse] = []


class ChatCompletionRequest(BaseModel):
    """Chat completion request."""

    message: str
    session_id: int
    use_rag: bool = False
    temperature: float = 0.7


class ChatCompletionResponse(BaseModel):
    """Chat completion response."""

    session_id: int
    assistant_message: str
    tokens_used: int
    source_documents: Optional[List[str]] = None


class ChatSessionStatsResponse(BaseModel):
    """Chat session statistics."""

    total_sessions: int
    active_sessions: int
    total_messages: int
    avg_session_length: float
    total_tokens_used: int


class RagContextResponse(BaseModel):
    """RAG context response."""

    document_chunks: List[dict]
    relevance_scores: List[float]
    total_tokens: int
