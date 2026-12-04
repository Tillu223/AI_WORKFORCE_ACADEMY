"""Learning path and course repositories."""

from typing import Optional
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload
from app.models.learning import LearningPath, Course, Module, Lesson
from app.repositories.base import BaseRepository


class LearningPathRepository(BaseRepository[LearningPath]):
    """Repository for learning paths."""

    def __init__(self, session: AsyncSession):
        """Initialize learning path repository."""
        super().__init__(session, LearningPath)

    async def get_by_tenant(
        self, tenant_id: int, skip: int = 0, limit: int = 100
    ):
        """Get learning paths for a tenant."""
        result = await self.session.execute(
            select(self.model)
            .where(self.model.tenant_id == tenant_id)
            .offset(skip)
            .limit(limit)
        )
        return result.scalars().all()

    async def get_featured(self, tenant_id: int, limit: int = 10):
        """Get featured learning paths."""
        result = await self.session.execute(
            select(self.model)
            .where(self.model.tenant_id == tenant_id)
            .where(self.model.is_featured == True)
            .where(self.model.is_published == True)
            .limit(limit)
        )
        return result.scalars().all()

    async def get_by_difficulty(
        self, tenant_id: int, difficulty_level: str, skip: int = 0, limit: int = 100
    ):
        """Get learning paths by difficulty level."""
        result = await self.session.execute(
            select(self.model)
            .where(self.model.tenant_id == tenant_id)
            .where(self.model.difficulty_level == difficulty_level)
            .where(self.model.is_published == True)
            .offset(skip)
            .limit(limit)
        )
        return result.scalars().all()

    async def get_with_courses(self, path_id: int):
        """Get learning path with all courses and modules."""
        result = await self.session.execute(
            select(self.model)
            .where(self.model.id == path_id)
            .options(
                joinedload(self.model.courses).joinedload(Course.modules)
            )
        )
        return result.scalars().unique().first()


class CourseRepository(BaseRepository[Course]):
    """Repository for courses."""

    def __init__(self, session: AsyncSession):
        """Initialize course repository."""
        super().__init__(session, Course)

    async def get_by_path(
        self, learning_path_id: int, skip: int = 0, limit: int = 100
    ):
        """Get courses in a learning path."""
        result = await self.session.execute(
            select(self.model)
            .where(self.model.learning_path_id == learning_path_id)
            .offset(skip)
            .limit(limit)
        )
        return result.scalars().all()

    async def get_by_tenant(
        self, tenant_id: int, skip: int = 0, limit: int = 100
    ):
        """Get all courses for a tenant via learning paths join."""
        result = await self.session.execute(
            select(self.model)
            .join(LearningPath, self.model.learning_path_id == LearningPath.id)
            .where(LearningPath.tenant_id == tenant_id)
            .offset(skip)
            .limit(limit)
        )
        return result.scalars().all()

    async def get_with_modules(self, course_id: int):
        """Get course with modules and lessons."""
        result = await self.session.execute(
            select(self.model)
            .where(self.model.id == course_id)
            .options(joinedload(self.model.modules).joinedload(Module.lessons))
        )
        return result.scalars().unique().first()

    async def get_published(
        self, learning_path_id: int, skip: int = 0, limit: int = 100
    ):
        """Get published courses."""
        result = await self.session.execute(
            select(self.model)
            .where(self.model.learning_path_id == learning_path_id)
            .where(self.model.is_published == True)
            .offset(skip)
            .limit(limit)
        )
        return result.scalars().all()


class ModuleRepository(BaseRepository[Module]):
    """Repository for modules."""

    def __init__(self, session: AsyncSession):
        """Initialize module repository."""
        super().__init__(session, Module)

    async def get_by_course(self, course_id: int, skip: int = 0, limit: int = 100):
        """Get modules in a course."""
        result = await self.session.execute(
            select(self.model)
            .where(self.model.course_id == course_id)
            .offset(skip)
            .limit(limit)
        )
        return result.scalars().all()

    async def get_with_lessons(self, module_id: int):
        """Get module with lessons."""
        result = await self.session.execute(
            select(self.model)
            .where(self.model.id == module_id)
            .options(joinedload(self.model.lessons))
        )
        return result.scalars().unique().first()


class LessonRepository(BaseRepository[Lesson]):
    """Repository for lessons."""

    def __init__(self, session: AsyncSession):
        """Initialize lesson repository."""
        super().__init__(session, Lesson)

    async def get_by_module(self, module_id: int, skip: int = 0, limit: int = 100):
        """Get lessons in a module."""
        result = await self.session.execute(
            select(self.model)
            .where(self.model.module_id == module_id)
            .offset(skip)
            .limit(limit)
        )
        return result.scalars().all()
