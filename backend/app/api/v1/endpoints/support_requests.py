"""Support request endpoints for trainees.

Phase 10D Implementation:
- All endpoints require trainee role and authentication
- User/tenant identity derived from get_current_user dependency
- Tenant isolation enforced at all data access points
- Never trust client-supplied user_id or tenant_id
"""

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_session
from app.models.user import User
from app.services.support import SupportService
from app.auth.dependencies import get_current_user, require_trainee
from app.schemas.support import (
    SupportRequestCreate,
    SupportRequestTraineeResponse,
)

router = APIRouter(prefix="/support-requests", tags=["support-requests"])


@router.get("/me", response_model=list[SupportRequestTraineeResponse])
async def list_my_requests(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    current_user: User = Depends(require_trainee),
    session: AsyncSession = Depends(get_session),
):
    """List support requests created by authenticated trainee.

    Security: Requires trainee role. User/tenant derived from JWT.
    """
    service = SupportService(session)
    requests = await service.get_trainee_requests(
        current_user.id, current_user.tenant_id, skip, limit
    )
    return [
        SupportRequestTraineeResponse(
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
            mentor_name=r.mentor.full_name if r.mentor else None,
        )
        for r in requests
    ]


@router.post("", response_model=SupportRequestTraineeResponse, status_code=status.HTTP_201_CREATED)
async def create_request(
    data: SupportRequestCreate,
    current_user: User = Depends(require_trainee),
    session: AsyncSession = Depends(get_session),
):
    """Create new support request.

    Security: Requires trainee role. User/tenant derived from JWT.
    Auto-assigns mentor if trainee has exactly one active mentor.
    """
    service = SupportService(session)
    request = await service.create_request(
        current_user.id, current_user.tenant_id, data
    )
    return SupportRequestTraineeResponse(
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
        mentor_name=None,
    )


@router.put("/{request_id}/status", response_model=SupportRequestTraineeResponse)
async def reopen_request(
    request_id: int,
    current_user: User = Depends(require_trainee),
    session: AsyncSession = Depends(get_session),
):
    """Reopen a resolved support request.

    Security: Requires trainee role. Can only reopen own requests that are resolved.
    """
    service = SupportService(session)
    request, error = await service.update_status_trainee(
        current_user.id, current_user.tenant_id, request_id, "open"
    )

    if error == "not_found":
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Support request not found",
        )
    elif error == "not_owner":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Cannot update request you did not create",
        )
    elif error == "can_only_reopen_resolved":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Can only reopen requests with 'resolved' status",
        )

    return SupportRequestTraineeResponse(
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
        mentor_name=request.mentor.full_name if request.mentor else None,
    )
