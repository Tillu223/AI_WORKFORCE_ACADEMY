"""Mentor endpoints.

Phase 10D Implementation:
- All endpoints require mentor role and authentication
- User/tenant identity derived from get_current_user dependency
- Tenant isolation enforced at all data access points
- Never trust client-supplied user_id or tenant_id
"""

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_session
from app.models.user import User
from app.services.mentor import MentorService
from app.services.support import SupportService
from app.auth.dependencies import get_current_user, require_mentor
from app.schemas.mentor import (
    TraineeListItem,
    TraineeProgressResponse,
    FeedbackCreate,
    FeedbackUpdate,
    FeedbackResponse,
)
from app.schemas.support import SupportRequestResponse

router = APIRouter(prefix="/mentors", tags=["mentors"])


@router.get("/me/trainees", response_model=list[TraineeListItem])
async def list_trainees(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    current_user: User = Depends(require_mentor),
    session: AsyncSession = Depends(get_session),
):
    """List trainees assigned to authenticated mentor.

    Security: Requires mentor role. User/tenant derived from JWT.
    """
    service = MentorService(session)
    return await service.get_trainees(current_user.id, current_user.tenant_id, skip, limit)


@router.get("/me/trainees/{trainee_id}/progress", response_model=TraineeProgressResponse)
async def get_trainee_progress(
    trainee_id: int,
    current_user: User = Depends(require_mentor),
    session: AsyncSession = Depends(get_session),
):
    """Get detailed progress for a specific trainee.

    Security: Requires mentor role. Can only access assigned trainees.
    """
    service = MentorService(session)
    progress = await service.get_trainee_progress(
        current_user.id, trainee_id, current_user.tenant_id
    )
    if not progress:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Trainee not found or not assigned to you",
        )
    return progress


@router.get("/me/feedback", response_model=list[FeedbackResponse])
async def list_feedback(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    current_user: User = Depends(require_mentor),
    session: AsyncSession = Depends(get_session),
):
    """List feedback given by authenticated mentor.

    Security: Requires mentor role. User/tenant derived from JWT.
    """
    service = MentorService(session)
    feedback_list = await service.get_feedback(
        current_user.id, current_user.tenant_id, skip, limit
    )
    return [
        FeedbackResponse(
            id=f.id,
            mentor_id=f.mentor_id,
            trainee_id=f.trainee_id,
            tenant_id=f.tenant_id,
            feedback_type=f.feedback_type,
            content=f.content,
            is_private=f.is_private,
            created_at=f.created_at,
            updated_at=f.updated_at,
        )
        for f in feedback_list
    ]


@router.post("/me/feedback", response_model=FeedbackResponse, status_code=status.HTTP_201_CREATED)
async def create_feedback(
    data: FeedbackCreate,
    current_user: User = Depends(require_mentor),
    session: AsyncSession = Depends(get_session),
):
    """Create feedback for a trainee.

    Security: Requires mentor role. Can only create feedback for assigned trainees.
    """
    service = MentorService(session)
    feedback = await service.create_feedback(
        current_user.id, current_user.tenant_id, data
    )
    if not feedback:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Cannot create feedback for unassigned trainee",
        )
    return FeedbackResponse(
        id=feedback.id,
        mentor_id=feedback.mentor_id,
        trainee_id=feedback.trainee_id,
        tenant_id=feedback.tenant_id,
        feedback_type=feedback.feedback_type,
        content=feedback.content,
        is_private=feedback.is_private,
        created_at=feedback.created_at,
        updated_at=feedback.updated_at,
    )


@router.put("/me/feedback/{feedback_id}", response_model=FeedbackResponse)
async def update_feedback(
    feedback_id: int,
    data: FeedbackUpdate,
    current_user: User = Depends(require_mentor),
    session: AsyncSession = Depends(get_session),
):
    """Update existing feedback.

    Security: Requires mentor role. Can only update own feedback.
    """
    service = MentorService(session)
    feedback = await service.update_feedback(
        current_user.id, current_user.tenant_id, feedback_id, data
    )
    if not feedback:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Feedback not found or not owned by you",
        )
    return FeedbackResponse(
        id=feedback.id,
        mentor_id=feedback.mentor_id,
        trainee_id=feedback.trainee_id,
        tenant_id=feedback.tenant_id,
        feedback_type=feedback.feedback_type,
        content=feedback.content,
        is_private=feedback.is_private,
        created_at=feedback.created_at,
        updated_at=feedback.updated_at,
    )


@router.get("/me/support-requests", response_model=list[SupportRequestResponse])
async def list_support_requests(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    current_user: User = Depends(require_mentor),
    session: AsyncSession = Depends(get_session),
):
    """List support requests for mentor's trainees.

    Security: Requires mentor role. Only returns requests from assigned trainees.
    """
    mentor_service = MentorService(session)
    support_service = SupportService(session)

    trainee_ids = await mentor_service.get_active_trainee_ids(
        current_user.id, current_user.tenant_id
    )

    requests = await support_service.get_mentor_requests(
        current_user.id, current_user.tenant_id, trainee_ids, skip, limit
    )

    return [
        SupportRequestResponse(
            id=r.id,
            trainee_id=r.trainee_id,
            mentor_id=r.mentor_id,
            tenant_id=r.tenant_id,
            subject=r.subject,
            content=r.content,
            priority=r.priority,
            status=r.status,
            created_at=r.created_at,
            updated_at=r.updated_at,
            resolved_at=r.resolved_at,
            trainee_name=r.trainee.full_name if r.trainee else None,
        )
        for r in requests
    ]


@router.put("/me/support-requests/{request_id}/status", response_model=SupportRequestResponse)
async def update_support_request_status(
    request_id: int,
    new_status: str = Query(..., description="New status: in_progress, resolved, closed"),
    current_user: User = Depends(require_mentor),
    session: AsyncSession = Depends(get_session),
):
    """Update support request status.

    Security: Requires mentor role. Can only update requests from assigned trainees.
    Status transitions enforced: open→in_progress→resolved→closed
    """
    mentor_service = MentorService(session)
    support_service = SupportService(session)

    trainee_ids = await mentor_service.get_active_trainee_ids(
        current_user.id, current_user.tenant_id
    )

    request, error = await support_service.update_status_mentor(
        current_user.id, current_user.tenant_id, request_id, new_status, trainee_ids
    )

    if error == "not_found":
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Support request not found",
        )
    elif error == "not_assigned":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Cannot update request for unassigned trainee",
        )
    elif error == "invalid_status":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid status value",
        )
    elif error == "invalid_transition":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid status transition",
        )

    return SupportRequestResponse(
        id=request.id,
        trainee_id=request.trainee_id,
        mentor_id=request.mentor_id,
        tenant_id=request.tenant_id,
        subject=request.subject,
        content=request.content,
        priority=request.priority,
        status=request.status,
        created_at=request.created_at,
        updated_at=request.updated_at,
        resolved_at=request.resolved_at,
        trainee_name=request.trainee.full_name if request.trainee else None,
    )
