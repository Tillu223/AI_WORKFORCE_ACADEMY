"""Tests for learning repositories."""

import pytest
from app.repositories.learning import (
    LearningPathRepository,
    CourseRepository,
    ModuleRepository,
    LessonRepository,
)
from app.models.learning import LearningPath, Course, Module, Lesson


@pytest.mark.asyncio
async def test_create_learning_path(test_session):
    """Test creating a learning path."""
    repo = LearningPathRepository(test_session)
    path_data = {
        "tenant_id": 1,
        "title": "Python 101",
        "description": "Learn Python",
        "estimated_hours": 10.0,
        "difficulty_level": "beginner",
        "is_published": False,
        "is_featured": False,
    }
    path = await repo.create(path_data)
    assert path.title == "Python 101"
    assert path.tenant_id == 1


@pytest.mark.asyncio
async def test_get_by_tenant(test_session):
    """Test getting paths by tenant."""
    repo = LearningPathRepository(test_session)
    await repo.create({
        "tenant_id": 1,
        "title": "Path 1",
        "description": "First",
        "estimated_hours": 5.0,
        "difficulty_level": "beginner",
        "is_published": False,
        "is_featured": False,
    })
    await repo.create({
        "tenant_id": 1,
        "title": "Path 2",
        "description": "Second",
        "estimated_hours": 10.0,
        "difficulty_level": "intermediate",
        "is_published": False,
        "is_featured": False,
    })
    await repo.create({
        "tenant_id": 2,
        "title": "Other Tenant Path",
        "description": "Different tenant",
        "estimated_hours": 5.0,
        "difficulty_level": "beginner",
        "is_published": False,
        "is_featured": False,
    })
    paths = await repo.get_by_tenant(tenant_id=1)
    assert len(paths) == 2
    assert all(p.tenant_id == 1 for p in paths)


@pytest.mark.asyncio
async def test_get_featured(test_session):
    """Test getting featured paths."""
    repo = LearningPathRepository(test_session)
    path1 = await repo.create({
        "tenant_id": 1,
        "title": "Featured Path",
        "description": "Featured",
        "estimated_hours": 5.0,
        "difficulty_level": "beginner",
        "is_published": True,
        "is_featured": True,
    })
    path2 = await repo.create({
        "tenant_id": 1,
        "title": "Not Featured",
        "description": "Not featured",
        "estimated_hours": 5.0,
        "difficulty_level": "beginner",
        "is_published": True,
        "is_featured": False,
    })
    featured = await repo.get_featured(tenant_id=1)
    assert len(featured) == 1
    assert featured[0].id == path1.id


@pytest.mark.asyncio
async def test_get_by_difficulty(test_session):
    """Test filtering by difficulty level."""
    repo = LearningPathRepository(test_session)
    await repo.create({
        "tenant_id": 1,
        "title": "Beginner Path",
        "description": "Beginner",
        "estimated_hours": 5.0,
        "difficulty_level": "beginner",
        "is_published": True,
        "is_featured": False,
    })
    await repo.create({
        "tenant_id": 1,
        "title": "Advanced Path",
        "description": "Advanced",
        "estimated_hours": 20.0,
        "difficulty_level": "advanced",
        "is_published": True,
        "is_featured": False,
    })
    beginner = await repo.get_by_difficulty(tenant_id=1, difficulty_level="beginner")
    assert len(beginner) == 1
    assert beginner[0].difficulty_level == "beginner"


@pytest.mark.asyncio
async def test_create_course(test_session):
    """Test creating a course."""
    repo = CourseRepository(test_session)
    course_data = {
        "learning_path_id": 1,
        "title": "Introduction to Python",
        "description": "Learn Python basics",
        "estimated_hours": 5.0,
        "order": 1,
        "is_published": False,
    }
    course = await repo.create(course_data)
    assert course.title == "Introduction to Python"
    assert course.order == 1


@pytest.mark.asyncio
async def test_get_courses_by_path(test_session):
    """Test getting courses in a path."""
    course_repo = CourseRepository(test_session)
    await course_repo.create({
        "learning_path_id": 1,
        "title": "Course 1",
        "description": "First",
        "estimated_hours": 5.0,
        "order": 1,
        "is_published": False,
    })
    await course_repo.create({
        "learning_path_id": 1,
        "title": "Course 2",
        "description": "Second",
        "estimated_hours": 10.0,
        "order": 2,
        "is_published": False,
    })
    await course_repo.create({
        "learning_path_id": 2,
        "title": "Other Path Course",
        "description": "Different path",
        "estimated_hours": 5.0,
        "order": 1,
        "is_published": False,
    })
    courses = await course_repo.get_by_path(learning_path_id=1)
    assert len(courses) == 2


@pytest.mark.asyncio
async def test_get_published_courses(test_session):
    """Test getting published courses."""
    course_repo = CourseRepository(test_session)
    await course_repo.create({
        "learning_path_id": 1,
        "title": "Published",
        "description": "Published course",
        "estimated_hours": 5.0,
        "order": 1,
        "is_published": True,
    })
    await course_repo.create({
        "learning_path_id": 1,
        "title": "Draft",
        "description": "Draft course",
        "estimated_hours": 5.0,
        "order": 2,
        "is_published": False,
    })
    published = await course_repo.get_published(learning_path_id=1)
    assert len(published) == 1
    assert published[0].is_published is True


@pytest.mark.asyncio
async def test_create_module(test_session):
    """Test creating a module."""
    repo = ModuleRepository(test_session)
    module_data = {
        "course_id": 1,
        "title": "Module 1",
        "description": "First module",
        "order": 1,
    }
    module = await repo.create(module_data)
    assert module.title == "Module 1"
    assert module.order == 1


@pytest.mark.asyncio
async def test_get_modules_by_course(test_session):
    """Test getting modules in a course."""
    repo = ModuleRepository(test_session)
    await repo.create({
        "course_id": 1,
        "title": "Module 1",
        "description": "First",
        "order": 1,
    })
    await repo.create({
        "course_id": 1,
        "title": "Module 2",
        "description": "Second",
        "order": 2,
    })
    modules = await repo.get_by_course(course_id=1)
    assert len(modules) == 2


@pytest.mark.asyncio
async def test_create_lesson(test_session):
    """Test creating a lesson."""
    repo = LessonRepository(test_session)
    lesson_data = {
        "module_id": 1,
        "title": "Lesson 1",
        "content": "Lesson content",
        "content_type": "text",
        "estimated_minutes": 30,
        "order": 1,
    }
    lesson = await repo.create(lesson_data)
    assert lesson.title == "Lesson 1"
    assert lesson.content_type == "text"


@pytest.mark.asyncio
async def test_get_lessons_by_module(test_session):
    """Test getting lessons in a module."""
    repo = LessonRepository(test_session)
    await repo.create({
        "module_id": 1,
        "title": "Lesson 1",
        "content": "Content 1",
        "content_type": "text",
        "estimated_minutes": 30,
        "order": 1,
    })
    await repo.create({
        "module_id": 1,
        "title": "Lesson 2",
        "content": "Content 2",
        "content_type": "video",
        "estimated_minutes": 45,
        "order": 2,
    })
    lessons = await repo.get_by_module(module_id=1)
    assert len(lessons) == 2
