"""Chat endpoints with AI coaching.

Phase 9A Security Remediation:
- All endpoints require authentication via JWT token
- User/tenant identity derived from get_current_user dependency
- Session ownership verified before access
- Never trust client-supplied user_id or tenant_id
"""

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_session
from app.services.chat import ChatService
from app.auth.dependencies import get_current_user
from app.models.user import User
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
    data: ChatSessionCreate,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    """Create new chat session for authenticated user.

    Security: User ID and tenant ID derived from JWT token.
    """
    service = ChatService(session)
    result = await service.create_session(
        tenant_id=current_user.tenant_id,
        user_id=current_user.id,
        data=data,
    )
    return result


@router.get("/sessions", response_model=list[ChatSessionResponse])
async def list_user_sessions(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    """List current user's chat sessions.

    Security: User ID and tenant ID derived from JWT token.
    """
    service = ChatService(session)
    sessions = await service.get_user_sessions(
        user_id=current_user.id,
        tenant_id=current_user.tenant_id,
        skip=skip,
        limit=limit,
    )
    return sessions


@router.get("/sessions/{session_id}", response_model=ChatSessionDetailResponse)
async def get_session_detail(
    session_id: int,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    """Get chat session with message history.

    Security: Requires authentication. Can only access own sessions.
    """
    service = ChatService(session)
    chat_session = await service.session_repo.get_with_messages(session_id)
    if not chat_session:
        raise HTTPException(status_code=404, detail="Session not found")

    # Verify session ownership
    if chat_session.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied: session belongs to another user",
        )

    # Verify tenant isolation
    if chat_session.tenant_id != current_user.tenant_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied: session belongs to different tenant",
        )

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
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    """Send message and get AI coaching response.

    Security: Requires authentication. Can only send to own sessions.
    """
    service = ChatService(session)

    # Verify session exists and belongs to user
    chat_session = await service.session_repo.get(session_id)
    if not chat_session:
        raise HTTPException(status_code=404, detail="Session not found")

    # Verify session ownership
    if chat_session.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied: session belongs to another user",
        )

    # Verify tenant isolation
    if chat_session.tenant_id != current_user.tenant_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied: session belongs to different tenant",
        )

    # Get completion
    response, tokens, sources = await service.get_completion(
        session_id=session_id,
        tenant_id=current_user.tenant_id,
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
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    """Close chat session.

    Security: Requires authentication. Can only close own sessions.
    """
    service = ChatService(session)

    # Verify session exists
    chat_session = await service.session_repo.get(session_id)
    if not chat_session:
        raise HTTPException(status_code=404, detail="Session not found")

    # Verify session ownership
    if chat_session.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied: session belongs to another user",
        )

    # Verify tenant isolation
    if chat_session.tenant_id != current_user.tenant_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied: session belongs to different tenant",
        )

    success = await service.delete_session(session_id, current_user.tenant_id)
    if not success:
        raise HTTPException(status_code=404, detail="Session not found")
    return {"success": True}


@router.get("/stats", response_model=ChatSessionStatsResponse)
async def get_stats(
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    """Get chat statistics for authenticated user's tenant.

    Security: Tenant ID derived from JWT token.
    """
    service = ChatService(session)
    stats = await service.get_session_stats(current_user.tenant_id)
    return ChatSessionStatsResponse(
        total_sessions=stats["total_sessions"],
        active_sessions=stats["active_sessions"],
        total_messages=stats["total_messages"],
        avg_session_length=stats["avg_session_length"],
        total_tokens_used=stats["total_tokens_used"],
    )
