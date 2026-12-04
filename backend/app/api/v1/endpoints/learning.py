"""Learning paths and courses endpoints.

Phase 9A Security Remediation:
- All endpoints require authentication via JWT token
- User/tenant identity derived from get_current_user dependency
- Admin role required for create/update/delete operations
- Enrollment uses authenticated user's ID, not client-supplied
- Tenant isolation enforced at all data access points
"""

from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_session
from app.services.learning import LearningPathService, CourseService
from app.auth.dependencies import get_current_user
from app.models.user import User
from app.schemas.learning import (
    LearningPathCreate,
    LearningPathUpdate,
    LearningPathResponse,
    CourseCreate,
    CourseUpdate,
    CourseResponse,
    EnrollmentResponse,
)

router = APIRouter(tags=["learning"])


def require_admin(current_user: User = Depends(get_current_user)) -> User:
    """Verify user has admin, hr, or instructor role for learning management."""
    allowed_roles = ("admin", "hr", "instructor", "mentor")
    has_role = any(role.name in allowed_roles for role in current_user.roles)
    if not has_role:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin, HR, or Instructor role required for this operation",
        )
    return current_user


@router.get("/learning-paths", response_model=list[LearningPathResponse])
async def list_learning_paths(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    """List learning paths for the authenticated user's tenant.

    Security: Requires authentication. Tenant ID derived from JWT.
    """
    service = LearningPathService(session)
    return await service.list_learning_paths(current_user.tenant_id, skip, limit)


@router.post("/learning-paths", response_model=LearningPathResponse)
async def create_learning_path(
    path: LearningPathCreate,
    current_user: User = Depends(require_admin),
    session: AsyncSession = Depends(get_session),
):
    """Create a new learning path.

    Security: Requires admin/instructor role. Tenant ID derived from JWT.
    """
    service = LearningPathService(session)
    return await service.create_learning_path(
        tenant_id=current_user.tenant_id,
        title=path.title,
        description=path.description,
        estimated_hours=path.estimated_hours,
        difficulty_level=path.difficulty_level,
        thumbnail_url=path.thumbnail_url,
    )


@router.get("/learning-paths/{path_id}", response_model=LearningPathResponse)
async def get_learning_path(
    path_id: int,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    """Get learning path details.

    Security: Requires authentication. Tenant isolation enforced.
    """
    service = LearningPathService(session)
    path = await service.get_learning_path(path_id)
    if not path:
        raise HTTPException(status_code=404, detail="Learning path not found")

    # Tenant isolation
    if path.tenant_id != current_user.tenant_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied: learning path belongs to different tenant",
        )
    return path


@router.put("/learning-paths/{path_id}", response_model=LearningPathResponse)
async def update_learning_path(
    path_id: int,
    update_data: LearningPathUpdate,
    current_user: User = Depends(require_admin),
    session: AsyncSession = Depends(get_session),
):
    """Update learning path.

    Security: Requires admin/instructor role. Can only update paths in own tenant.
    """
    service = LearningPathService(session)

    # Check tenant isolation first
    existing_path = await service.get_learning_path(path_id)
    if not existing_path:
        raise HTTPException(status_code=404, detail="Learning path not found")
    if existing_path.tenant_id != current_user.tenant_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied: learning path belongs to different tenant",
        )

    path = await service.update_learning_path(path_id, **update_data.dict(exclude_unset=True))
    if not path:
        raise HTTPException(status_code=404, detail="Learning path not found")
    return path


@router.delete("/learning-paths/{path_id}")
async def delete_learning_path(
    path_id: int,
    current_user: User = Depends(require_admin),
    session: AsyncSession = Depends(get_session),
):
    """Delete learning path.

    Security: Requires admin/instructor role. Can only delete paths in own tenant.
    """
    service = LearningPathService(session)

    # Check tenant isolation first
    existing_path = await service.get_learning_path(path_id)
    if not existing_path:
        raise HTTPException(status_code=404, detail="Learning path not found")
    if existing_path.tenant_id != current_user.tenant_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied: learning path belongs to different tenant",
        )

    success = await service.delete_learning_path(path_id)
    if not success:
        raise HTTPException(status_code=404, detail="Learning path not found")
    return {"message": "Learning path deleted"}


@router.post("/learning-paths/{path_id}/enroll", response_model=EnrollmentResponse)
async def enroll_in_learning_path(
    path_id: int,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    """Enroll current authenticated user in learning path.

    Security: User ID derived from JWT token. Cannot enroll other users.
    Tenant isolation enforced.
    """
    service = LearningPathService(session)

    path = await service.get_learning_path(path_id)
    if not path:
        raise HTTPException(status_code=404, detail="Learning path not found")

    # Tenant isolation
    if path.tenant_id != current_user.tenant_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied: learning path belongs to different tenant",
        )

    existing = await service.check_enrollment(current_user.id, path_id)
    if existing:
        raise HTTPException(status_code=409, detail="User already enrolled")

    enrollment = await service.enroll_user(current_user.id, path_id)
    return EnrollmentResponse(
        message="Successfully enrolled",
        learning_path_id=path_id,
        enrolled_at=enrollment.enrolled_at,
    )


@router.get("/courses", response_model=list[CourseResponse])
async def list_courses(
    learning_path_id: Optional[int] = Query(None, description="Filter by learning path ID"),
    all_tenant_courses: Optional[bool] = Query(None, description="Fetch all courses for user's tenant"),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    """List courses, optionally filtered by learning path or tenant.

    Security: Requires authentication. Tenant ID derived from JWT (never client-supplied).
    - If all_tenant_courses=true: Returns all courses for user's tenant (single query)
    - If learning_path_id provided: Returns courses for that path (tenant isolation enforced)
    - Must provide at least one filter
    """
    service = CourseService(session)

    if all_tenant_courses:
        return await service.list_courses_by_tenant(current_user.tenant_id, skip, limit)

    if not learning_path_id:
        raise HTTPException(
            status_code=400,
            detail="learning_path_id or all_tenant_courses=true is required"
        )

    # Verify learning path belongs to user's tenant
    lp_service = LearningPathService(session)
    path = await lp_service.get_learning_path(learning_path_id)
    if not path:
        raise HTTPException(status_code=404, detail="Learning path not found")
    if path.tenant_id != current_user.tenant_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied: learning path belongs to different tenant",
        )

    return await service.list_courses(learning_path_id, skip, limit)


@router.post("/courses", response_model=CourseResponse)
async def create_course(
    course: CourseCreate,
    current_user: User = Depends(require_admin),
    session: AsyncSession = Depends(get_session),
):
    """Create a new course.

    Security: Requires admin/instructor role. Must be in a learning path owned by user's tenant.
    """
    service = CourseService(session)

    # Verify learning path belongs to user's tenant
    lp_service = LearningPathService(session)
    path = await lp_service.get_learning_path(course.learning_path_id)
    if not path:
        raise HTTPException(status_code=404, detail="Learning path not found")
    if path.tenant_id != current_user.tenant_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied: learning path belongs to different tenant",
        )

    return await service.create_course(
        learning_path_id=course.learning_path_id,
        title=course.title,
        description=course.description,
        estimated_hours=course.estimated_hours,
        order=course.order,
        thumbnail_url=course.thumbnail_url,
    )
