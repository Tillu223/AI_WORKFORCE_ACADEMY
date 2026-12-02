"""Learning paths and courses endpoints."""

from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_session
from app.services.learning import LearningPathService, CourseService
from app.schemas.learning import (
    LearningPathCreate,
    LearningPathUpdate,
    LearningPathResponse,
    CourseCreate,
    CourseUpdate,
    CourseResponse,
    EnrollmentResponse,
)

router = APIRouter(prefix="/api/v1", tags=["learning"])


@router.get("/learning-paths", response_model=list[LearningPathResponse])
async def list_learning_paths(
    tenant_id: int = Query(..., description="Tenant ID"),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    session: AsyncSession = Depends(get_session),
):
    """List learning paths for a tenant."""
    service = LearningPathService(session)
    return await service.list_learning_paths(tenant_id, skip, limit)


@router.post("/learning-paths", response_model=LearningPathResponse)
async def create_learning_path(
    tenant_id: int = Query(..., description="Tenant ID"),
    path: LearningPathCreate = None,
    session: AsyncSession = Depends(get_session),
):
    """Create a new learning path."""
    if not path:
        raise HTTPException(status_code=400, detail="Learning path data required")

    service = LearningPathService(session)
    return await service.create_learning_path(
        tenant_id=tenant_id,
        title=path.title,
        description=path.description,
        estimated_hours=path.estimated_hours,
        difficulty_level=path.difficulty_level,
        thumbnail_url=path.thumbnail_url,
    )


@router.get("/learning-paths/{path_id}", response_model=LearningPathResponse)
async def get_learning_path(
    path_id: int,
    session: AsyncSession = Depends(get_session),
):
    """Get learning path details."""
    service = LearningPathService(session)
    path = await service.get_learning_path(path_id)
    if not path:
        raise HTTPException(status_code=404, detail="Learning path not found")
    return path


@router.put("/learning-paths/{path_id}", response_model=LearningPathResponse)
async def update_learning_path(
    path_id: int,
    update_data: LearningPathUpdate,
    session: AsyncSession = Depends(get_session),
):
    """Update learning path."""
    service = LearningPathService(session)
    path = await service.update_learning_path(path_id, **update_data.dict(exclude_unset=True))
    if not path:
        raise HTTPException(status_code=404, detail="Learning path not found")
    return path


@router.delete("/learning-paths/{path_id}")
async def delete_learning_path(
    path_id: int,
    session: AsyncSession = Depends(get_session),
):
    """Delete learning path."""
    service = LearningPathService(session)
    success = await service.delete_learning_path(path_id)
    if not success:
        raise HTTPException(status_code=404, detail="Learning path not found")
    return {"message": "Learning path deleted"}


@router.post("/learning-paths/{path_id}/enroll", response_model=EnrollmentResponse)
async def enroll_in_learning_path(
    path_id: int,
    user_id: int = Query(..., description="User ID"),
    session: AsyncSession = Depends(get_session),
):
    """Enroll user in learning path."""
    service = LearningPathService(session)

    path = await service.get_learning_path(path_id)
    if not path:
        raise HTTPException(status_code=404, detail="Learning path not found")

    existing = await service.check_enrollment(user_id, path_id)
    if existing:
        raise HTTPException(status_code=409, detail="User already enrolled")

    enrollment = await service.enroll_user(user_id, path_id)
    return EnrollmentResponse(
        message="Successfully enrolled",
        learning_path_id=path_id,
        enrolled_at=enrollment.enrolled_at,
    )


@router.get("/courses", response_model=list[CourseResponse])
async def list_courses(
    learning_path_id: Optional[int] = Query(None, description="Filter by learning path ID"),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    session: AsyncSession = Depends(get_session),
):
    """List courses, optionally filtered by learning path."""
    service = CourseService(session)

    if not learning_path_id:
        raise HTTPException(status_code=400, detail="learning_path_id is required")

    return await service.list_courses(learning_path_id, skip, limit)


@router.post("/courses", response_model=CourseResponse)
async def create_course(
    course: CourseCreate,
    session: AsyncSession = Depends(get_session),
):
    """Create a new course."""
    service = CourseService(session)
    return await service.create_course(
        learning_path_id=course.learning_path_id,
        title=course.title,
        description=course.description,
        estimated_hours=course.estimated_hours,
        order=course.order,
        thumbnail_url=course.thumbnail_url,
    )
