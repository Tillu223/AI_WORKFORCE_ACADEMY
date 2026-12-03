"""Enrollment API endpoints.

Phase 7.9.1: User Enrollment Management

Security:
- All endpoints require authentication via JWT token
- User identity is derived from get_current_user dependency
- User ID is NEVER accepted from client input
- Tenant isolation is enforced - users can only access enrollments within their tenant
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_session
from app.auth.dependencies import get_current_user
from app.models.user import User
from app.services.enrollment import EnrollmentService
from app.schemas.enrollment import (
    CourseEnrollmentResponse,
    CourseEnrollmentWithDetails,
    LearningPathEnrollmentResponse,
    LearningPathEnrollmentWithDetails,
    MyEnrollmentsResponse,
)


router = APIRouter(prefix="/enrollments", tags=["enrollments"])


# =============================================================================
# My Enrollments (all enrollments for current user)
# =============================================================================


@router.get("/me", response_model=MyEnrollmentsResponse)
async def get_my_enrollments(
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    """Get all enrollments for the authenticated user.

    Security: User identity is derived from the authenticated JWT token.
    Returns only enrollments within the user's tenant.
    """
    service = EnrollmentService(session)
    return await service.get_my_enrollments(current_user)


# =============================================================================
# Learning Path Enrollment Endpoints
# =============================================================================


@router.get("/learning-paths", response_model=list[LearningPathEnrollmentWithDetails])
async def get_my_learning_path_enrollments(
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    """Get all learning path enrollments for the authenticated user.

    Security: User identity is derived from the authenticated JWT token.
    """
    service = EnrollmentService(session)
    return await service.get_my_learning_path_enrollments(current_user)


@router.post(
    "/learning-paths/{learning_path_id}",
    response_model=LearningPathEnrollmentResponse,
    status_code=201,
)
async def enroll_in_learning_path(
    learning_path_id: int,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    """Enroll the authenticated user in a learning path.

    Security: User identity is derived from the authenticated JWT token.
    Users can only enroll in learning paths within their tenant.
    """
    service = EnrollmentService(session)
    try:
        return await service.enroll_in_learning_path(current_user, learning_path_id)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except PermissionError as e:
        raise HTTPException(status_code=403, detail=str(e))


@router.delete("/learning-paths/{learning_path_id}", status_code=204)
async def unenroll_from_learning_path(
    learning_path_id: int,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    """Unenroll the authenticated user from a learning path.

    Security: User identity is derived from the authenticated JWT token.
    """
    service = EnrollmentService(session)
    try:
        await service.unenroll_from_learning_path(current_user, learning_path_id)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except PermissionError as e:
        raise HTTPException(status_code=403, detail=str(e))


@router.get(
    "/learning-paths/{learning_path_id}",
    response_model=LearningPathEnrollmentResponse,
)
async def get_learning_path_enrollment(
    learning_path_id: int,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    """Get the authenticated user's enrollment in a specific learning path.

    Security: User identity is derived from the authenticated JWT token.
    """
    service = EnrollmentService(session)
    enrollment = await service.get_learning_path_enrollment(
        current_user, learning_path_id
    )
    if not enrollment:
        raise HTTPException(status_code=404, detail="Not enrolled in this learning path")
    return enrollment


@router.get("/learning-paths/{learning_path_id}/check")
async def check_learning_path_enrollment(
    learning_path_id: int,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    """Check if the authenticated user is enrolled in a learning path.

    Security: User identity is derived from the authenticated JWT token.

    Returns:
        {"enrolled": true/false}
    """
    service = EnrollmentService(session)
    enrolled = await service.check_learning_path_enrollment(
        current_user, learning_path_id
    )
    return {"enrolled": enrolled}


# =============================================================================
# Course Enrollment Endpoints
# =============================================================================


@router.get("/courses", response_model=list[CourseEnrollmentWithDetails])
async def get_my_course_enrollments(
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    """Get all course enrollments for the authenticated user.

    Security: User identity is derived from the authenticated JWT token.
    """
    service = EnrollmentService(session)
    return await service.get_my_course_enrollments(current_user)


@router.post(
    "/courses/{course_id}",
    response_model=CourseEnrollmentResponse,
    status_code=201,
)
async def enroll_in_course(
    course_id: int,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    """Enroll the authenticated user in a course.

    Security: User identity is derived from the authenticated JWT token.
    Users can only enroll in courses within their tenant.
    """
    service = EnrollmentService(session)
    try:
        return await service.enroll_in_course(current_user, course_id)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except PermissionError as e:
        raise HTTPException(status_code=403, detail=str(e))


@router.delete("/courses/{course_id}", status_code=204)
async def unenroll_from_course(
    course_id: int,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    """Unenroll the authenticated user from a course.

    Security: User identity is derived from the authenticated JWT token.
    """
    service = EnrollmentService(session)
    try:
        await service.unenroll_from_course(current_user, course_id)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except PermissionError as e:
        raise HTTPException(status_code=403, detail=str(e))


@router.get("/courses/{course_id}", response_model=CourseEnrollmentResponse)
async def get_course_enrollment(
    course_id: int,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    """Get the authenticated user's enrollment in a specific course.

    Security: User identity is derived from the authenticated JWT token.
    """
    service = EnrollmentService(session)
    enrollment = await service.get_course_enrollment(current_user, course_id)
    if not enrollment:
        raise HTTPException(status_code=404, detail="Not enrolled in this course")
    return enrollment


@router.get("/courses/{course_id}/check")
async def check_course_enrollment(
    course_id: int,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    """Check if the authenticated user is enrolled in a course.

    Security: User identity is derived from the authenticated JWT token.

    Returns:
        {"enrolled": true/false}
    """
    service = EnrollmentService(session)
    enrolled = await service.check_course_enrollment(current_user, course_id)
    return {"enrolled": enrolled}
