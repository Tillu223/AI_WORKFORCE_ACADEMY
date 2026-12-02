"""Assignment endpoints."""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_session
from app.services.assignment import AssignmentService
from app.schemas.assignment import (
    AssignmentCreate,
    AssignmentUpdate,
    AssignmentResponse,
    UserAssignmentCreate,
    UserAssignmentResponse,
    SubmissionCreate,
    SubmissionGradeRequest,
    AssignmentStatsResponse,
)

router = APIRouter(prefix="/assignments", tags=["assignments"])


@router.get("", response_model=list[AssignmentResponse])
async def list_assignments(
    tenant_id: int = Query(...),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    session: AsyncSession = Depends(get_session),
):
    """List assignments for tenant."""
    service = AssignmentService(session)
    return await service.get_tenant_assignments(tenant_id, skip, limit)


@router.post("", response_model=AssignmentResponse)
async def create_assignment(
    tenant_id: int = Query(...),
    created_by: int = Query(...),
    assignment: AssignmentCreate = None,
    session: AsyncSession = Depends(get_session),
):
    """Create new assignment."""
    service = AssignmentService(session)
    db_assignment = await service.create_assignment(tenant_id, created_by, assignment)
    await session.commit()
    await session.refresh(db_assignment)
    return db_assignment


@router.get("/{assignment_id}", response_model=AssignmentResponse)
async def get_assignment(
    assignment_id: int,
    session: AsyncSession = Depends(get_session),
):
    """Get assignment details."""
    service = AssignmentService(session)
    assignment = await service.get_assignment(assignment_id)
    if not assignment:
        raise HTTPException(status_code=404, detail="Assignment not found")
    return assignment


@router.put("/{assignment_id}", response_model=AssignmentResponse)
async def update_assignment(
    assignment_id: int,
    update_data: AssignmentUpdate,
    session: AsyncSession = Depends(get_session),
):
    """Update assignment."""
    service = AssignmentService(session)
    assignment = await service.update_assignment(assignment_id, update_data)
    if not assignment:
        raise HTTPException(status_code=404, detail="Assignment not found")
    await session.commit()
    await session.refresh(assignment)
    return assignment


@router.post("/{assignment_id}/publish", response_model=AssignmentResponse)
async def publish_assignment(
    assignment_id: int,
    session: AsyncSession = Depends(get_session),
):
    """Publish assignment."""
    service = AssignmentService(session)
    assignment = await service.publish_assignment(assignment_id)
    if not assignment:
        raise HTTPException(status_code=404, detail="Assignment not found")
    await session.commit()
    await session.refresh(assignment)
    return assignment


@router.delete("/{assignment_id}")
async def delete_assignment(
    assignment_id: int,
    session: AsyncSession = Depends(get_session),
):
    """Delete assignment."""
    service = AssignmentService(session)
    success = await service.delete_assignment(assignment_id)
    if not success:
        raise HTTPException(status_code=404, detail="Assignment not found")
    await session.commit()
    return {"message": "Assignment deleted"}


@router.post("/{assignment_id}/submit", response_model=UserAssignmentResponse)
async def submit_assignment(
    assignment_id: int,
    user_id: int = Query(...),
    submission: SubmissionCreate = None,
    session: AsyncSession = Depends(get_session),
):
    """Submit assignment."""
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
    tenant_id: int = Query(...),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    session: AsyncSession = Depends(get_session),
):
    """Get all submissions for assignment."""
    service = AssignmentService(session)
    return await service.get_assignment_submissions(
        assignment_id, tenant_id, skip, limit
    )


@router.post("/{assignment_id}/grade/{user_id}", response_model=UserAssignmentResponse)
async def grade_submission(
    assignment_id: int,
    user_id: int,
    grader_id: int = Query(...),
    grade_data: SubmissionGradeRequest = None,
    session: AsyncSession = Depends(get_session),
):
    """Grade user submission."""
    service = AssignmentService(session)
    user_assignment = await service.grade_submission(
        user_id, assignment_id, grader_id, grade_data
    )
    if not user_assignment:
        raise HTTPException(status_code=404, detail="Assignment not found")
    await session.commit()
    await session.refresh(user_assignment)
    return user_assignment


@router.get("/{assignment_id}/stats", response_model=AssignmentStatsResponse)
async def get_stats(
    assignment_id: int,
    session: AsyncSession = Depends(get_session),
):
    """Get assignment statistics."""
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
