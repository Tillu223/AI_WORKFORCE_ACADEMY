"""Chat endpoints with AI coaching."""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_session
from app.services.chat import ChatService
from app.schemas.chat import (
    ChatSessionCreate,
    ChatSessionResponse,
    ChatMessageResponse,
    ChatSessionDetailResponse,
    ChatCompletionRequest,
    ChatCompletionResponse,
    ChatSessionStatsResponse,
)

router = APIRouter(prefix="/chat", tags=["chat"])


@router.post("/sessions", response_model=ChatSessionResponse)
async def create_session(
    tenant_id: int = Query(...),
    user_id: int = Query(...),
    data: ChatSessionCreate = None,
    session: AsyncSession = Depends(get_session),
):
    """Create new chat session."""
    if not data:
        raise HTTPException(status_code=400, detail="Session data required")

    service = ChatService(session)
    result = await service.create_session(
        tenant_id=tenant_id, user_id=user_id, data=data
    )
    return result


@router.get("/sessions", response_model=list[ChatSessionResponse])
async def list_user_sessions(
    user_id: int = Query(...),
    tenant_id: int = Query(...),
    skip: int = Query(0),
    limit: int = Query(100),
    session: AsyncSession = Depends(get_session),
):
    """List user's chat sessions."""
    service = ChatService(session)
    sessions = await service.get_user_sessions(
        user_id=user_id, tenant_id=tenant_id, skip=skip, limit=limit
    )
    return sessions


@router.get("/sessions/{session_id}", response_model=ChatSessionDetailResponse)
async def get_session_detail(
    session_id: int,
    session: AsyncSession = Depends(get_session),
):
    """Get chat session with message history."""
    service = ChatService(session)
    chat_session = await service.session_repo.get_with_messages(session_id)
    if not chat_session:
        raise HTTPException(status_code=404, detail="Session not found")

    messages = await service.message_repo.get_by_session(session_id)
    return ChatSessionDetailResponse(
        id=chat_session.id,
        user_id=chat_session.user_id,
        title=chat_session.title,
        context=chat_session.context,
        is_active=chat_session.is_active,
        lesson_id=chat_session.lesson_id,
        total_messages=chat_session.total_messages,
        created_at=chat_session.created_at,
        updated_at=chat_session.updated_at,
        messages=messages,
    )


@router.post("/sessions/{session_id}/messages", response_model=ChatCompletionResponse)
async def send_message(
    session_id: int,
    request: ChatCompletionRequest,
    tenant_id: int = Query(...),
    session: AsyncSession = Depends(get_session),
):
    """Send message and get AI coaching response."""
    service = ChatService(session)

    # Verify session exists
    chat_session = await service.session_repo.get(session_id)
    if not chat_session or chat_session.tenant_id != tenant_id:
        raise HTTPException(status_code=404, detail="Session not found")

    # Get completion
    response, tokens, sources = await service.get_completion(
        session_id=session_id,
        tenant_id=tenant_id,
        user_message=request.message,
        use_rag=request.use_rag,
        temperature=request.temperature,
    )

    return ChatCompletionResponse(
        session_id=session_id,
        assistant_message=response,
        tokens_used=tokens,
        source_documents=[s["content"] for s in sources] if sources else None,
    )


@router.delete("/sessions/{session_id}")
async def close_session(
    session_id: int,
    tenant_id: int = Query(...),
    session: AsyncSession = Depends(get_session),
):
    """Close chat session."""
    service = ChatService(session)
    success = await service.delete_session(session_id, tenant_id)
    if not success:
        raise HTTPException(status_code=404, detail="Session not found")
    return {"success": True}


@router.get("/stats", response_model=ChatSessionStatsResponse)
async def get_stats(
    tenant_id: int = Query(...),
    session: AsyncSession = Depends(get_session),
):
    """Get chat statistics for tenant."""
    service = ChatService(session)
    stats = await service.get_session_stats(tenant_id)
    return ChatSessionStatsResponse(
        total_sessions=stats["total_sessions"],
        active_sessions=stats["active_sessions"],
        total_messages=stats["total_messages"],
        avg_session_length=stats["avg_session_length"],
        total_tokens_used=stats["total_tokens_used"],
    )
