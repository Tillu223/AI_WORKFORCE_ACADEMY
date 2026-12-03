"""Assignment endpoints.

Phase 9A Security Remediation:
- All endpoints require authentication via JWT token
- User/tenant identity derived from get_current_user dependency
- Admin/instructor role required for assignment management
- Tenant isolation enforced at all data access points
- Never trust client-supplied user_id or tenant_id
"""

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_session
from app.models.user import User
from app.services.assignment import AssignmentService
from app.repositories.user import UserRepository
from app.repositories.assignment import AssignmentRepository
from app.auth.dependencies import get_current_user, require_role
from app.schemas.assignment import (
    AssignmentCreate,
    AssignmentUpdate,
    AssignmentResponse,
    UserAssignmentCreate,
    UserAssignmentResponse,
    SubmissionRequest,
    SubmissionGradeRequest,
    AssignmentStatsResponse,
)
from app.schemas.progress import MyAssignmentSubmissionResponse, AssignmentSubmissionHistoryItem

router = APIRouter(prefix="/assignments", tags=["assignments"])


def require_instructor(current_user: User = Depends(get_current_user)) -> User:
    """Verify user has instructor or admin role for assignment management."""
    allowed_roles = ("admin", "instructor", "mentor")
    has_role = any(role.name in allowed_roles for role in current_user.roles)
    if not has_role:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Instructor or Admin role required for this operation",
        )
    return current_user


@router.get("", response_model=list[AssignmentResponse])
async def list_assignments(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    """List assignments for authenticated user's tenant.

    Security: Requires authentication. Tenant ID derived from JWT.
    """
    service = AssignmentService(session)
    return await service.get_tenant_assignments(current_user.tenant_id, skip, limit)


@router.post("", response_model=AssignmentResponse)
async def create_assignment(
    assignment: AssignmentCreate,
    current_user: User = Depends(require_instructor),
    session: AsyncSession = Depends(get_session),
):
    """Create new assignment.

    Security: Requires instructor/admin role. Tenant and creator derived from JWT.
    """
    service = AssignmentService(session)
    db_assignment = await service.create_assignment(
        current_user.tenant_id, current_user.id, assignment
    )
    await session.commit()
    await session.refresh(db_assignment)
    return db_assignment


@router.get("/{assignment_id}", response_model=AssignmentResponse)
async def get_assignment(
    assignment_id: int,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    """Get assignment details.

    Security: Requires authentication. Tenant isolation enforced.
    """
    service = AssignmentService(session)
    assignment = await service.get_assignment(assignment_id)
    if not assignment:
        raise HTTPException(status_code=404, detail="Assignment not found")

    # Tenant isolation
    if assignment.tenant_id != current_user.tenant_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied: assignment belongs to different tenant",
        )
    return assignment


@router.put("/{assignment_id}", response_model=AssignmentResponse)
async def update_assignment(
    assignment_id: int,
    update_data: AssignmentUpdate,
    current_user: User = Depends(require_instructor),
    session: AsyncSession = Depends(get_session),
):
    """Update assignment.

    Security: Requires instructor/admin role. Can only update own tenant's assignments.
    """
    service = AssignmentService(session)

    # Verify tenant isolation
    existing = await service.get_assignment(assignment_id)
    if not existing:
        raise HTTPException(status_code=404, detail="Assignment not found")
    if existing.tenant_id != current_user.tenant_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied: assignment belongs to different tenant",
        )

    assignment = await service.update_assignment(assignment_id, update_data)
    if not assignment:
        raise HTTPException(status_code=404, detail="Assignment not found")
    await session.commit()
    await session.refresh(assignment)
    return assignment


@router.post("/{assignment_id}/publish", response_model=AssignmentResponse)
async def publish_assignment(
    assignment_id: int,
    current_user: User = Depends(require_instructor),
    session: AsyncSession = Depends(get_session),
):
    """Publish assignment.

    Security: Requires instructor/admin role. Can only publish own tenant's assignments.
    """
    service = AssignmentService(session)

    # Verify tenant isolation
    existing = await service.get_assignment(assignment_id)
    if not existing:
        raise HTTPException(status_code=404, detail="Assignment not found")
    if existing.tenant_id != current_user.tenant_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied: assignment belongs to different tenant",
        )

    assignment = await service.publish_assignment(assignment_id)
    if not assignment:
        raise HTTPException(status_code=404, detail="Assignment not found")
    await session.commit()
    await session.refresh(assignment)
    return assignment


@router.delete("/{assignment_id}")
async def delete_assignment(
    assignment_id: int,
    current_user: User = Depends(require_instructor),
    session: AsyncSession = Depends(get_session),
):
    """Delete assignment.

    Security: Requires instructor/admin role. Can only delete own tenant's assignments.
    """
    service = AssignmentService(session)

    # Verify tenant isolation
    existing = await service.get_assignment(assignment_id)
    if not existing:
        raise HTTPException(status_code=404, detail="Assignment not found")
    if existing.tenant_id != current_user.tenant_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied: assignment belongs to different tenant",
        )

    success = await service.delete_assignment(assignment_id)
    if not success:
        raise HTTPException(status_code=404, detail="Assignment not found")
    await session.commit()
    return {"message": "Assignment deleted"}


@router.post("/{assignment_id}/assign", response_model=UserAssignmentResponse)
async def assign_to_user(
    assignment_id: int,
    target_user_id: int = Query(...),
    current_user: User = Depends(require_instructor),
    session: AsyncSession = Depends(get_session),
):
    """Assign assignment to user.

    Security: Requires instructor/admin role. Tenant isolation enforced.
    """
    tenant_id = current_user.tenant_id

    user_repo = UserRepository(session)
    target_user = await user_repo.get(target_user_id)
    if not target_user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Target user not found",
        )

    if target_user.tenant_id != tenant_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Cannot assign work across tenant boundaries",
        )

    assignment_repo = AssignmentRepository(session)
    assignment = await assignment_repo.get(assignment_id)
    if not assignment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Assignment not found",
        )

    if assignment.tenant_id != tenant_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied: assignment belongs to different tenant",
        )

    service = AssignmentService(session)
    user_assignment = await service.assign_to_user(tenant_id, target_user_id, assignment_id)
    if not user_assignment:
        raise HTTPException(status_code=400, detail="Cannot assign assignment")
    await session.commit()
    await session.refresh(user_assignment)
    return user_assignment


@router.post("/{assignment_id}/submit", response_model=UserAssignmentResponse)
async def submit_assignment(
    assignment_id: int,
    submission: SubmissionRequest = None,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    """Submit assignment (authenticated user submits their own work).

    Security: User ID derived from JWT. Tenant isolation enforced.
    """
    user_id = current_user.id
    tenant_id = current_user.tenant_id

    assignment_repo = AssignmentRepository(session)
    assignment = await assignment_repo.get(assignment_id)
    if not assignment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Assignment not found",
        )

    if assignment.tenant_id != tenant_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied: assignment belongs to different tenant",
        )

    service = AssignmentService(session)
    user_assignment = await service.submit_assignment(user_id, assignment_id, submission)
    if not user_assignment:
        raise HTTPException(status_code=400, detail="Cannot submit assignment")
    await session.commit()
    await session.refresh(user_assignment)
    return user_assignment


@router.get("/{assignment_id}/submissions", response_model=list[UserAssignmentResponse])
async def get_submissions(
    assignment_id: int,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    current_user: User = Depends(require_instructor),
    session: AsyncSession = Depends(get_session),
):
    """Get all submissions for assignment.

    Security: Requires instructor/admin role. Tenant isolation enforced.
    """
    # Verify assignment belongs to user's tenant
    assignment_repo = AssignmentRepository(session)
    assignment = await assignment_repo.get(assignment_id)
    if not assignment:
        raise HTTPException(status_code=404, detail="Assignment not found")

    if assignment.tenant_id != current_user.tenant_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied: assignment belongs to different tenant",
        )

    service = AssignmentService(session)
    return await service.get_assignment_submissions(
        assignment_id, current_user.tenant_id, skip, limit
    )


@router.post("/{assignment_id}/grade/{target_user_id}", response_model=UserAssignmentResponse)
async def grade_submission(
    assignment_id: int,
    target_user_id: int,
    grade_data: SubmissionGradeRequest = None,
    current_user: User = Depends(require_instructor),
    session: AsyncSession = Depends(get_session),
):
    """Grade user submission.

    Security: Requires instructor/admin role. Tenant isolation enforced.
    """
    tenant_id = current_user.tenant_id
    grader_id = current_user.id

    user_repo = UserRepository(session)
    target_user = await user_repo.get(target_user_id)
    if not target_user or target_user.tenant_id != tenant_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )

    assignment_repo = AssignmentRepository(session)
    assignment = await assignment_repo.get(assignment_id)
    if not assignment or assignment.tenant_id != tenant_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Assignment not found",
        )

    service = AssignmentService(session)
    user_assignment = await service.grade_submission(
        target_user_id, assignment_id, grader_id, grade_data
    )
    if not user_assignment:
        raise HTTPException(status_code=404, detail="Assignment not found")
    await session.commit()
    await session.refresh(user_assignment)
    return user_assignment


@router.get("/{assignment_id}/stats", response_model=AssignmentStatsResponse)
async def get_stats(
    assignment_id: int,
    current_user: User = Depends(require_instructor),
    session: AsyncSession = Depends(get_session),
):
    """Get assignment statistics.

    Security: Requires instructor/admin role. Tenant isolation enforced.
    """
    # Verify assignment belongs to user's tenant
    assignment_repo = AssignmentRepository(session)
    assignment = await assignment_repo.get(assignment_id)
    if not assignment:
        raise HTTPException(status_code=404, detail="Assignment not found")

    if assignment.tenant_id != current_user.tenant_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied: assignment belongs to different tenant",
        )

    service = AssignmentService(session)
    stats = await service.get_assignment_stats(assignment_id)
    if not stats:
        raise HTTPException(status_code=404, detail="Assignment not found")
    return {
        "assignment_id": assignment_id,
        "total_submissions": stats[0] or 0,
        "graded_submissions": stats[1] or 0,
        "average_score": float(stats[2]) if stats[2] else 0.0,
        "highest_score": float(stats[3]) if stats[3] else 0.0,
        "lowest_score": float(stats[4]) if stats[4] else 0.0,
    }


@router.get("/me/submissions", response_model=list[MyAssignmentSubmissionResponse])
async def get_my_submissions(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    """Get authenticated user's assignment submissions with history.

    Security: User identity derived from JWT token. Users can only view their own submissions.
    """
    service = AssignmentService(session)
    return await service.get_user_submission_history(current_user, skip, limit)


@router.get("/{assignment_id}/me", response_model=MyAssignmentSubmissionResponse)
async def get_my_assignment_submission(
    assignment_id: int,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    """Get authenticated user's submission for a specific assignment.

    Security: User identity derived from JWT token. Users can only view their own submissions.
    """
    assignment_repo = AssignmentRepository(session)
    assignment = await assignment_repo.get(assignment_id)
    if not assignment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Assignment not found",
        )

    if assignment.tenant_id != current_user.tenant_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Cannot access assignment from another tenant",
        )

    service = AssignmentService(session)
    result = await service.get_user_assignment_submission(current_user, assignment_id)
    if not result:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No submission found for this assignment",
        )
    return result
