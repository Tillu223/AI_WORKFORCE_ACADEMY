"""Learning path and course service."""

from typing import Optional
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.learning import LearningPath, Course, Module, Lesson
from app.repositories.learning import (
    LearningPathRepository,
    CourseRepository,
    ModuleRepository,
    LessonRepository,
)


class LearningPathService:
    """Service for learning path operations."""

    def __init__(self, session: AsyncSession):
        """Initialize service."""
        self.session = session
        self.path_repo = LearningPathRepository(session)
        self.course_repo = CourseRepository(session)

    async def create_learning_path(
        self, tenant_id: int, title: str, description: str, estimated_hours: float,
        difficulty_level: str, icon: Optional[str] = None
    ) -> LearningPath:
        """Create a new learning path."""
        path_data = {
            "tenant_id": tenant_id,
            "title": title,
            "description": description,
            "estimated_hours": estimated_hours,
            "difficulty_level": difficulty_level,
            "icon": icon,
            "is_published": False,
            "is_featured": False,
        }
        return await self.path_repo.create(path_data)

    async def get_learning_path(self, path_id: int) -> Optional[LearningPath]:
        """Get learning path by ID."""
        return await self.path_repo.get_with_courses(path_id)

    async def list_learning_paths(
        self, tenant_id: int, skip: int = 0, limit: int = 100
    ):
        """List learning paths for a tenant."""
        return await self.path_repo.get_by_tenant(tenant_id, skip, limit)

    async def get_featured_paths(self, tenant_id: int, limit: int = 10):
        """Get featured learning paths."""
        return await self.path_repo.get_featured(tenant_id, limit)

    async def get_paths_by_difficulty(
        self, tenant_id: int, difficulty_level: str, skip: int = 0, limit: int = 100
    ):
        """Get learning paths by difficulty level."""
        return await self.path_repo.get_by_difficulty(
            tenant_id, difficulty_level, skip, limit
        )

    async def update_learning_path(
        self, path_id: int, **kwargs
    ) -> Optional[LearningPath]:
        """Update learning path."""
        return await self.path_repo.update(path_id, kwargs)

    async def publish_learning_path(self, path_id: int) -> Optional[LearningPath]:
        """Publish a learning path."""
        return await self.path_repo.update(path_id, {"is_published": True})

    async def feature_learning_path(self, path_id: int) -> Optional[LearningPath]:
        """Mark learning path as featured."""
        return await self.path_repo.update(path_id, {"is_featured": True})

    async def delete_learning_path(self, path_id: int) -> bool:
        """Delete learning path and all related data."""
        return await self.path_repo.delete(path_id)

    async def enroll_user(
        self, user_id: int, learning_path_id: int
    ) -> bool:
        """Enroll user in learning path."""
        from sqlalchemy import insert
        from app.models.learning import user_learning_path

        await self.session.execute(
            insert(user_learning_path).values(
                user_id=user_id,
                learning_path_id=learning_path_id,
            )
        )
        await self.session.commit()
        return True

    async def check_enrollment(
        self, user_id: int, learning_path_id: int
    ) -> bool:
        """Check if user is enrolled in learning path."""
        from sqlalchemy import select
        from app.models.learning import user_learning_path

        result = await self.session.execute(
            select(user_learning_path).where(
                (user_learning_path.c.user_id == user_id)
                & (user_learning_path.c.learning_path_id == learning_path_id)
            )
        )
        return result.first() is not None


class CourseService:
    """Service for course operations."""

    def __init__(self, session: AsyncSession):
        """Initialize service."""
        self.session = session
        self.course_repo = CourseRepository(session)
        self.module_repo = ModuleRepository(session)
        self.lesson_repo = LessonRepository(session)

    async def create_course(
        self,
        learning_path_id: int,
        title: str,
        description: str,
        estimated_hours: float,
        order: int,
        tenant_id: int = None,
    ) -> Course:
        """Create a new course."""
        course_data = {
            "learning_path_id": learning_path_id,
            "title": title,
            "description": description,
            "estimated_hours": estimated_hours,
            "order": order,
            "is_published": False,
        }
        if tenant_id is not None:
            course_data["tenant_id"] = tenant_id
        return await self.course_repo.create(course_data)

    async def get_course(self, course_id: int) -> Optional[Course]:
        """Get course with modules and lessons."""
        return await self.course_repo.get_with_modules(course_id)

    async def list_courses(
        self, learning_path_id: int, skip: int = 0, limit: int = 100
    ):
        """List courses in a learning path."""
        return await self.course_repo.get_by_path(learning_path_id, skip, limit)

    async def list_courses_by_tenant(
        self, tenant_id: int, skip: int = 0, limit: int = 100
    ):
        """List all courses for a tenant (via learning paths join)."""
        return await self.course_repo.get_by_tenant(tenant_id, skip, limit)

    async def get_published_courses(
        self, learning_path_id: int, skip: int = 0, limit: int = 100
    ):
        """Get published courses."""
        return await self.course_repo.get_published(learning_path_id, skip, limit)

    async def update_course(self, course_id: int, **kwargs) -> Optional[Course]:
        """Update course."""
        return await self.course_repo.update(course_id, kwargs)

    async def publish_course(self, course_id: int) -> Optional[Course]:
        """Publish a course."""
        return await self.course_repo.update(course_id, {"is_published": True})

    async def delete_course(self, course_id: int) -> bool:
        """Delete course and all related data."""
        return await self.course_repo.delete(course_id)

    async def create_module(
        self, course_id: int, title: str, order: int, description: Optional[str] = None
    ) -> Module:
        """Create a module."""
        module_data = {
            "course_id": course_id,
            "title": title,
            "description": description,
            "order": order,
        }
        return await self.module_repo.create(module_data)

    async def create_lesson(
        self,
        module_id: int,
        title: str,
        content: str,
        content_type: str,
        estimated_minutes: int,
        order: int,
    ) -> Lesson:
        """Create a lesson."""
        lesson_data = {
            "module_id": module_id,
            "title": title,
            "content": content,
            "content_type": content_type,
            "estimated_minutes": estimated_minutes,
            "order": order,
        }
        return await self.lesson_repo.create(lesson_data)

    async def get_module(self, module_id: int) -> Optional[Module]:
        """Get module with lessons."""
        return await self.module_repo.get_with_lessons(module_id)

    async def get_lesson(self, lesson_id: int) -> Optional[Lesson]:
        """Get lesson."""
        return await self.lesson_repo.get_by_id(lesson_id)
