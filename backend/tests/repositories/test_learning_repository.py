"""Tests for learning repositories."""

import pytest
from sqlalchemy import delete
from app.repositories.learning import (
    LearningPathRepository,
    CourseRepository,
    ModuleRepository,
    LessonRepository,
)
from app.models.learning import LearningPath, Course, Module, Lesson
from app.models.organization import Tenant


@pytest.fixture
async def clean_learning(test_session):
    """Clear learning data and create test hierarchy."""
    # Clean up all learning-related data
    await test_session.execute(delete(Lesson))
    await test_session.execute(delete(Module))
    await test_session.execute(delete(Course))
    await test_session.execute(delete(LearningPath))
    await test_session.commit()

    # Reuse tenant 1 from conftest (ID=1), create tenant 2 for multi-tenant tests
    tenant_id = 1
    user_id = 1

    # Create tenant 2
    tenant2 = Tenant(
        organization_id=1,
        name="Test Tenant 2",
        slug="test-tenant-2",
        is_active=True,
    )
    test_session.add(tenant2)
    await test_session.flush()
    tenant2_id = tenant2.id

    # Create learning path for tenant 1
    learning_path = LearningPath(
        tenant_id=tenant_id,
        title="Test Path",
        description="Test",
        estimated_hours=10.0,
        difficulty_level="beginner",
        is_published=False,
        is_featured=False,
        created_by=user_id,
    )
    test_session.add(learning_path)
    await test_session.flush()

    # Create course
    course = Course(
        learning_path_id=learning_path.id,
        tenant_id=tenant_id,
        title="Test Course",
        description="Test",
        estimated_hours=5.0,
        order=1,
        is_published=False,
        created_by=user_id,
    )
    test_session.add(course)
    await test_session.flush()

    # Create module
    module = Module(
        course_id=course.id,
        tenant_id=tenant_id,
        title="Test Module",
        description="Test",
        order=1,
        created_by=user_id,
    )
    test_session.add(module)
    await test_session.flush()

    # Create lesson
    lesson = Lesson(
        module_id=module.id,
        tenant_id=tenant_id,
        title="Test Lesson",
        content="Test content",
        content_type="text",
        estimated_minutes=30,
        order=1,
        created_by=user_id,
    )
    test_session.add(lesson)
    await test_session.commit()

    # Return context with generated IDs for tests to use
    return {
        "session": test_session,
        "tenant1_id": tenant_id,
        "tenant2_id": tenant2_id,
        "learning_path_id": learning_path.id,
        "course_id": course.id,
        "module_id": module.id,
        "lesson_id": lesson.id,
        "user_id": user_id,
    }


@pytest.mark.asyncio
async def test_create_learning_path(clean_learning):
    """Test creating a learning path."""
    ctx = clean_learning
    repo = LearningPathRepository(ctx["session"])
    path_data = {
        "tenant_id": ctx["tenant1_id"],
        "title": "Python 101",
        "description": "Learn Python",
        "estimated_hours": 10.0,
        "difficulty_level": "beginner",
        "is_published": False,
        "is_featured": False,
        "created_by": ctx["user_id"],
    }
    path = await repo.create(path_data)
    assert path.title == "Python 101"
    assert path.tenant_id == ctx["tenant1_id"]


@pytest.mark.asyncio
async def test_get_by_tenant(clean_learning):
    """Test getting paths by tenant."""
    ctx = clean_learning
    repo = LearningPathRepository(ctx["session"])

    # Create additional path for tenant 1
    await repo.create({
        "tenant_id": ctx["tenant1_id"],
        "title": "Path 2",
        "description": "Second",
        "estimated_hours": 10.0,
        "difficulty_level": "intermediate",
        "is_published": False,
        "is_featured": False,
        "created_by": ctx["user_id"],
    })

    # Create path for tenant 2
    await repo.create({
        "tenant_id": ctx["tenant2_id"],
        "title": "Other Tenant Path",
        "description": "Different tenant",
        "estimated_hours": 5.0,
        "difficulty_level": "beginner",
        "is_published": False,
        "is_featured": False,
        "created_by": ctx["user_id"],
    })

    # Should get fixture path + Path 2 = 2 paths
    paths = await repo.get_by_tenant(tenant_id=ctx["tenant1_id"])
    assert len(paths) == 2
    assert all(p.tenant_id == ctx["tenant1_id"] for p in paths)


@pytest.mark.asyncio
async def test_get_featured(clean_learning):
    """Test getting featured paths."""
    ctx = clean_learning
    repo = LearningPathRepository(ctx["session"])

    # Create a featured path
    featured_path = await repo.create({
        "tenant_id": ctx["tenant1_id"],
        "title": "Featured Path",
        "description": "Featured",
        "estimated_hours": 5.0,
        "difficulty_level": "beginner",
        "is_published": True,
        "is_featured": True,
        "created_by": ctx["user_id"],
    })

    # Fixture path is not featured, so only the new one should be returned
    featured = await repo.get_featured(tenant_id=ctx["tenant1_id"])
    assert len(featured) == 1
    assert featured[0].id == featured_path.id


@pytest.mark.asyncio
async def test_get_by_difficulty(clean_learning):
    """Test filtering by difficulty level."""
    ctx = clean_learning
    repo = LearningPathRepository(ctx["session"])

    # Create a published beginner path (method filters for published only)
    await repo.create({
        "tenant_id": ctx["tenant1_id"],
        "title": "Beginner Path",
        "description": "Beginner",
        "estimated_hours": 5.0,
        "difficulty_level": "beginner",
        "is_published": True,
        "is_featured": False,
        "created_by": ctx["user_id"],
    })

    # Create a published advanced path
    await repo.create({
        "tenant_id": ctx["tenant1_id"],
        "title": "Advanced Path",
        "description": "Advanced",
        "estimated_hours": 20.0,
        "difficulty_level": "advanced",
        "is_published": True,
        "is_featured": False,
        "created_by": ctx["user_id"],
    })

    beginner = await repo.get_by_difficulty(tenant_id=ctx["tenant1_id"], difficulty_level="beginner")
    assert len(beginner) == 1
    assert beginner[0].difficulty_level == "beginner"


@pytest.mark.asyncio
async def test_create_course(clean_learning):
    """Test creating a course."""
    ctx = clean_learning
    repo = CourseRepository(ctx["session"])
    course_data = {
        "learning_path_id": ctx["learning_path_id"],
        "tenant_id": ctx["tenant1_id"],
        "title": "Introduction to Python",
        "description": "Learn Python basics",
        "estimated_hours": 5.0,
        "order": 2,
        "is_published": False,
        "created_by": ctx["user_id"],
    }
    course = await repo.create(course_data)
    assert course.title == "Introduction to Python"
    assert course.order == 2


@pytest.mark.asyncio
async def test_get_courses_by_path(clean_learning):
    """Test getting courses in a path."""
    ctx = clean_learning
    course_repo = CourseRepository(ctx["session"])
    path_repo = LearningPathRepository(ctx["session"])

    # Create another course in the same path (fixture already has one)
    await course_repo.create({
        "learning_path_id": ctx["learning_path_id"],
        "tenant_id": ctx["tenant1_id"],
        "title": "Course 2",
        "description": "Second",
        "estimated_hours": 10.0,
        "order": 2,
        "is_published": False,
        "created_by": ctx["user_id"],
    })

    # Create a different path and course
    path2 = await path_repo.create({
        "tenant_id": ctx["tenant1_id"],
        "title": "Another Path",
        "description": "Different path",
        "estimated_hours": 5.0,
        "difficulty_level": "beginner",
        "is_published": False,
        "is_featured": False,
        "created_by": ctx["user_id"],
    })
    await course_repo.create({
        "learning_path_id": path2.id,
        "tenant_id": ctx["tenant1_id"],
        "title": "Other Path Course",
        "description": "Different path",
        "estimated_hours": 5.0,
        "order": 1,
        "is_published": False,
        "created_by": ctx["user_id"],
    })

    # Should get fixture course + Course 2 = 2 courses
    courses = await course_repo.get_by_path(learning_path_id=ctx["learning_path_id"])
    assert len(courses) == 2


@pytest.mark.asyncio
async def test_get_published_courses(clean_learning):
    """Test getting published courses."""
    ctx = clean_learning
    course_repo = CourseRepository(ctx["session"])

    # Create a published course (fixture course is not published)
    await course_repo.create({
        "learning_path_id": ctx["learning_path_id"],
        "tenant_id": ctx["tenant1_id"],
        "title": "Published",
        "description": "Published course",
        "estimated_hours": 5.0,
        "order": 2,
        "is_published": True,
        "created_by": ctx["user_id"],
    })

    published = await course_repo.get_published(learning_path_id=ctx["learning_path_id"])
    assert len(published) == 1
    assert published[0].is_published is True


@pytest.mark.asyncio
async def test_create_module(clean_learning):
    """Test creating a module."""
    ctx = clean_learning
    repo = ModuleRepository(ctx["session"])
    module_data = {
        "course_id": ctx["course_id"],
        "tenant_id": ctx["tenant1_id"],
        "title": "Module 2",
        "description": "Second module",
        "order": 2,
        "created_by": ctx["user_id"],
    }
    module = await repo.create(module_data)
    assert module.title == "Module 2"
    assert module.order == 2


@pytest.mark.asyncio
async def test_get_modules_by_course(clean_learning):
    """Test getting modules in a course."""
    ctx = clean_learning
    repo = ModuleRepository(ctx["session"])

    # Create another module in the same course (fixture already has one)
    await repo.create({
        "course_id": ctx["course_id"],
        "tenant_id": ctx["tenant1_id"],
        "title": "Module 2",
        "description": "Second",
        "order": 2,
        "created_by": ctx["user_id"],
    })

    # Should get fixture module + Module 2 = 2 modules
    modules = await repo.get_by_course(course_id=ctx["course_id"])
    assert len(modules) == 2


@pytest.mark.asyncio
async def test_create_lesson(clean_learning):
    """Test creating a lesson."""
    ctx = clean_learning
    repo = LessonRepository(ctx["session"])
    lesson_data = {
        "module_id": ctx["module_id"],
        "tenant_id": ctx["tenant1_id"],
        "title": "Lesson 2",
        "content": "Lesson content",
        "content_type": "text",
        "estimated_minutes": 30,
        "order": 2,
        "created_by": ctx["user_id"],
    }
    lesson = await repo.create(lesson_data)
    assert lesson.title == "Lesson 2"
    assert lesson.content_type == "text"


@pytest.mark.asyncio
async def test_get_lessons_by_module(clean_learning):
    """Test getting lessons in a module."""
    ctx = clean_learning
    repo = LessonRepository(ctx["session"])

    # Create another lesson in the same module (fixture already has one)
    await repo.create({
        "module_id": ctx["module_id"],
        "tenant_id": ctx["tenant1_id"],
        "title": "Lesson 2",
        "content": "Content 2",
        "content_type": "video",
        "estimated_minutes": 45,
        "order": 2,
        "created_by": ctx["user_id"],
    })

    # Should get fixture lesson + Lesson 2 = 2 lessons
    lessons = await repo.get_by_module(module_id=ctx["module_id"])
    assert len(lessons) == 2
