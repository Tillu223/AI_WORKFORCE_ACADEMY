"""Progress tracking repositories.

Phase 7.9.4: Course Progress Tracking
"""

from typing import Optional
from sqlalchemy import select, func, and_
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload
from app.models.progress import LessonProgress
from app.models.learning import Lesson, Module, Course
from app.repositories.base import BaseRepository


class LessonProgressRepository(BaseRepository[LessonProgress]):
    """Repository for lesson progress tracking."""

    def __init__(self, session: AsyncSession):
        """Initialize lesson progress repository."""
        super().__init__(session, LessonProgress)

    async def get_by_user_lesson(
        self, user_id: int, lesson_id: int
    ) -> Optional[LessonProgress]:
        """Get user's progress for a specific lesson."""
        result = await self.session.execute(
            select(self.model).where(
                and_(
                    self.model.user_id == user_id,
                    self.model.lesson_id == lesson_id
                )
            )
        )
        return result.scalars().first()

    async def get_user_course_progress(
        self, user_id: int, course_id: int, tenant_id: int
    ) -> list[LessonProgress]:
        """Get all lesson progress for a user in a course."""
        result = await self.session.execute(
            select(self.model)
            .where(
                and_(
                    self.model.user_id == user_id,
                    self.model.course_id == course_id,
                    self.model.tenant_id == tenant_id
                )
            )
            .options(joinedload(self.model.lesson))
        )
        return result.scalars().unique().all()

    async def get_completed_lessons_count(
        self, user_id: int, course_id: int
    ) -> int:
        """Get count of completed lessons for user in a course."""
        result = await self.session.execute(
            select(func.count(self.model.id))
            .where(
                and_(
                    self.model.user_id == user_id,
                    self.model.course_id == course_id,
                    self.model.is_completed == True
                )
            )
        )
        return result.scalar() or 0

    async def get_total_lessons_in_course(self, course_id: int) -> int:
        """Get total number of lessons in a course."""
        result = await self.session.execute(
            select(func.count(Lesson.id))
            .join(Module, Lesson.module_id == Module.id)
            .where(Module.course_id == course_id)
        )
        return result.scalar() or 0

    async def get_user_all_progress(
        self, user_id: int, tenant_id: int
    ) -> list[LessonProgress]:
        """Get all lesson progress for a user."""
        result = await self.session.execute(
            select(self.model)
            .where(
                and_(
                    self.model.user_id == user_id,
                    self.model.tenant_id == tenant_id
                )
            )
            .options(
                joinedload(self.model.lesson),
                joinedload(self.model.course)
            )
        )
        return result.scalars().unique().all()

    async def mark_lesson_complete(
        self, progress: LessonProgress
    ) -> LessonProgress:
        """Mark a lesson as complete."""
        from datetime import datetime
        progress.is_completed = True
        progress.completed_at = datetime.utcnow()
        return await self.update(progress)

    async def mark_lesson_incomplete(
        self, progress: LessonProgress
    ) -> LessonProgress:
        """Mark a lesson as incomplete."""
        progress.is_completed = False
        progress.completed_at = None
        return await self.update(progress)
