"""Progress tracking endpoints.

Phase 7.9.4: Course Progress Tracking

Security Requirements:
1. Every endpoint uses get_current_user dependency to extract user from JWT
2. User identity is derived from authenticated JWT context
3. Tenant identity is derived from the authenticated user's validated context
4. Never trust client-supplied user_id or tenant_id
5. Prevent cross-user and cross-tenant access
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_session
from app.auth.dependencies import get_current_user
from app.models.user import User
from app.services.progress import ProgressService
from app.schemas.progress import (
    LessonProgressResponse,
    CourseProgressResponse,
    OverallProgressResponse,
)

router = APIRouter(prefix="/progress", tags=["progress"])


@router.post(
    "/lessons/{lesson_id}/complete",
    response_model=LessonProgressResponse,
    summary="Mark lesson as complete",
    description="Mark a lesson as complete for the authenticated user. User identity is derived from JWT token."
)
async def mark_lesson_complete(
    lesson_id: int,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    """Mark a lesson as complete.

    Security: User ID is derived from JWT token, not from request.
    """
    service = ProgressService(session)
    try:
        progress = await service.mark_lesson_complete(current_user, lesson_id)
        return progress
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
    except PermissionError as e:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=str(e)
        )


@router.post(
    "/lessons/{lesson_id}/incomplete",
    response_model=LessonProgressResponse,
    summary="Mark lesson as incomplete",
    description="Mark a lesson as incomplete for the authenticated user."
)
async def mark_lesson_incomplete(
    lesson_id: int,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    """Mark a lesson as incomplete."""
    service = ProgressService(session)
    try:
        progress = await service.mark_lesson_incomplete(current_user, lesson_id)
        if not progress:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Progress record not found"
            )
        return progress
    except PermissionError as e:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=str(e)
        )


@router.get(
    "/lessons/{lesson_id}",
    response_model=LessonProgressResponse,
    summary="Get lesson progress",
    description="Get the authenticated user's progress for a specific lesson."
)
async def get_lesson_progress(
    lesson_id: int,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    """Get user's progress for a specific lesson."""
    service = ProgressService(session)
    try:
        progress = await service.get_lesson_progress(current_user, lesson_id)
        if not progress:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Progress record not found"
            )
        return progress
    except PermissionError as e:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=str(e)
        )


@router.get(
    "/courses/{course_id}",
    response_model=CourseProgressResponse,
    summary="Get course progress",
    description="Get the authenticated user's progress for a course including all lesson completion status."
)
async def get_course_progress(
    course_id: int,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    """Get user's progress for a course."""
    service = ProgressService(session)
    try:
        progress = await service.get_course_progress(current_user, course_id)
        return progress
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
    except PermissionError as e:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=str(e)
        )


@router.get(
    "/me",
    response_model=OverallProgressResponse,
    summary="Get overall progress",
    description="Get the authenticated user's overall progress across all enrolled courses."
)
async def get_overall_progress(
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    """Get user's overall progress."""
    service = ProgressService(session)
    progress = await service.get_overall_progress(current_user)
    return progress
