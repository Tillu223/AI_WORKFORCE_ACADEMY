"""Progress tracking service.

Phase 7.9.4: Course Progress Tracking
Security: User identity is derived from authenticated User object, never from client input.
"""

from typing import Optional
from datetime import datetime
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload
from app.models.user import User
from app.models.progress import LessonProgress
from app.models.learning import Lesson, Module, Course
from app.models.enrollment import CourseEnrollment
from app.repositories.progress import LessonProgressRepository


class ProgressService:
    """Service for progress tracking operations."""

    def __init__(self, session: AsyncSession):
        """Initialize progress service."""
        self.session = session
        self.progress_repo = LessonProgressRepository(session)

    async def mark_lesson_complete(
        self, user: User, lesson_id: int
    ) -> LessonProgress:
        """Mark a lesson as complete for the authenticated user.

        Security: User identity comes from the authenticated User object.
        """
        lesson = await self._get_lesson_with_course(lesson_id)
        if not lesson:
            raise ValueError("Lesson not found")

        course = lesson.module.course
        if course.tenant_id != user.tenant_id:
            raise PermissionError("Cannot access lesson from another tenant")

        progress = await self.progress_repo.get_by_user_lesson(user.id, lesson_id)

        if progress:
            if not progress.is_completed:
                return await self.progress_repo.mark_lesson_complete(progress)
            return progress

        progress_data = {
            "tenant_id": user.tenant_id,
            "user_id": user.id,
            "lesson_id": lesson_id,
            "course_id": course.id,
            "is_completed": True,
            "completed_at": datetime.utcnow(),
        }
        return await self.progress_repo.create(progress_data)

    async def mark_lesson_incomplete(
        self, user: User, lesson_id: int
    ) -> Optional[LessonProgress]:
        """Mark a lesson as incomplete for the authenticated user."""
        progress = await self.progress_repo.get_by_user_lesson(user.id, lesson_id)
        if not progress:
            return None
        if progress.tenant_id != user.tenant_id:
            raise PermissionError("Cannot access progress from another tenant")
        return await self.progress_repo.mark_lesson_incomplete(progress)

    async def get_lesson_progress(
        self, user: User, lesson_id: int
    ) -> Optional[LessonProgress]:
        """Get user's progress for a specific lesson."""
        progress = await self.progress_repo.get_by_user_lesson(user.id, lesson_id)
        if progress and progress.tenant_id != user.tenant_id:
            raise PermissionError("Cannot access progress from another tenant")
        return progress

    async def get_course_progress(
        self, user: User, course_id: int
    ) -> dict:
        """Get user's progress for a course."""
        course = await self._get_course(course_id)
        if not course:
            raise ValueError("Course not found")

        if course.tenant_id != user.tenant_id:
            raise PermissionError("Cannot access course from another tenant")

        total_lessons = await self._count_lessons_in_course(course_id)
        completed = await self.progress_repo.get_completed_lessons_count(
            user.id, course_id
        )
        progress_list = await self.progress_repo.get_user_course_progress(
            user.id, course_id, user.tenant_id
        )

        percentage = (completed / total_lessons * 100) if total_lessons > 0 else 0.0

        return {
            "course_id": course_id,
            "course_title": course.title,
            "total_lessons": total_lessons,
            "completed_lessons": completed,
            "progress_percentage": round(percentage, 2),
            "lesson_progress": progress_list,
        }

    async def get_overall_progress(self, user: User) -> dict:
        """Get user's overall progress across all enrolled courses."""
        enrollments = await self._get_user_enrollments(user.id, user.tenant_id)

        courses_progress = []
        total_lessons_completed = 0

        for enrollment in enrollments:
            course = enrollment.course
            if not course:
                continue

            total_lessons = await self._count_lessons_in_course(course.id)
            completed = await self.progress_repo.get_completed_lessons_count(
                user.id, course.id
            )
            total_lessons_completed += completed

            percentage = (completed / total_lessons * 100) if total_lessons > 0 else 0.0

            courses_progress.append({
                "course_id": course.id,
                "course_title": course.title,
                "total_lessons": total_lessons,
                "completed_lessons": completed,
                "progress_percentage": round(percentage, 2),
            })

        completed_courses = sum(
            1 for cp in courses_progress
            if cp["progress_percentage"] == 100.0
        )

        return {
            "total_courses_enrolled": len(enrollments),
            "total_courses_completed": completed_courses,
            "total_lessons_completed": total_lessons_completed,
            "courses_progress": courses_progress,
        }

    async def _get_lesson_with_course(self, lesson_id: int) -> Optional[Lesson]:
        """Get lesson with its module and course."""
        result = await self.session.execute(
            select(Lesson)
            .where(Lesson.id == lesson_id)
            .options(
                joinedload(Lesson.module).joinedload(Module.course)
            )
        )
        return result.scalars().first()

    async def _get_course(self, course_id: int) -> Optional[Course]:
        """Get course by ID."""
        result = await self.session.execute(
            select(Course).where(Course.id == course_id)
        )
        return result.scalars().first()

    async def _count_lessons_in_course(self, course_id: int) -> int:
        """Count total lessons in a course."""
        result = await self.session.execute(
            select(func.count(Lesson.id))
            .join(Module, Lesson.module_id == Module.id)
            .where(Module.course_id == course_id)
        )
        return result.scalar() or 0

    async def _get_user_enrollments(
        self, user_id: int, tenant_id: int
    ) -> list[CourseEnrollment]:
        """Get user's course enrollments."""
        result = await self.session.execute(
            select(CourseEnrollment)
            .where(
                CourseEnrollment.user_id == user_id,
                CourseEnrollment.tenant_id == tenant_id
            )
            .options(joinedload(CourseEnrollment.course))
        )
        return result.scalars().unique().all()
