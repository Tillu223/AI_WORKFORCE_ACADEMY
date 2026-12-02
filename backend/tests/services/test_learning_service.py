"""Tests for learning service."""

import pytest
from app.services.learning import LearningPathService, CourseService
from app.schemas.learning import LearningPathCreate, CourseCreate


@pytest.mark.asyncio
async def test_create_learning_path(test_session):
    """Test creating a learning path."""
    service = LearningPathService(test_session)
    path = await service.create_learning_path(
        tenant_id=1,
        title="Python Fundamentals",
        description="Learn Python basics",
        estimated_hours=10.0,
        difficulty_level="beginner",
        thumbnail_url="https://example.com/python.jpg",
    )
    assert path.title == "Python Fundamentals"
    assert path.tenant_id == 1
    assert path.is_published is False
    assert path.is_featured is False


@pytest.mark.asyncio
async def test_get_learning_path(test_session):
    """Test retrieving a learning path."""
    service = LearningPathService(test_session)
    created = await service.create_learning_path(
        tenant_id=1,
        title="Advanced Python",
        description="Master Python",
        estimated_hours=20.0,
        difficulty_level="advanced",
    )
    retrieved = await service.get_learning_path(created.id)
    assert retrieved is not None
    assert retrieved.title == "Advanced Python"


@pytest.mark.asyncio
async def test_list_learning_paths(test_session):
    """Test listing learning paths."""
    service = LearningPathService(test_session)
    await service.create_learning_path(
        tenant_id=1,
        title="Path 1",
        description="First path",
        estimated_hours=5.0,
        difficulty_level="beginner",
    )
    await service.create_learning_path(
        tenant_id=1,
        title="Path 2",
        description="Second path",
        estimated_hours=10.0,
        difficulty_level="intermediate",
    )
    paths = await service.list_learning_paths(tenant_id=1)
    assert len(paths) == 2


@pytest.mark.asyncio
async def test_publish_learning_path(test_session):
    """Test publishing a learning path."""
    service = LearningPathService(test_session)
    created = await service.create_learning_path(
        tenant_id=1,
        title="Publishable Path",
        description="Test publishing",
        estimated_hours=5.0,
        difficulty_level="beginner",
    )
    published = await service.publish_learning_path(created.id)
    assert published.is_published is True


@pytest.mark.asyncio
async def test_feature_learning_path(test_session):
    """Test marking a path as featured."""
    service = LearningPathService(test_session)
    created = await service.create_learning_path(
        tenant_id=1,
        title="Featured Path",
        description="To be featured",
        estimated_hours=5.0,
        difficulty_level="beginner",
    )
    featured = await service.feature_learning_path(created.id)
    assert featured.is_featured is True


@pytest.mark.asyncio
async def test_get_featured_paths(test_session):
    """Test retrieving featured paths."""
    service = LearningPathService(test_session)
    path1 = await service.create_learning_path(
        tenant_id=1,
        title="Featured",
        description="Featured path",
        estimated_hours=5.0,
        difficulty_level="beginner",
    )
    await service.feature_learning_path(path1.id)
    await service.publish_learning_path(path1.id)

    path2 = await service.create_learning_path(
        tenant_id=1,
        title="Not Featured",
        description="Regular path",
        estimated_hours=5.0,
        difficulty_level="beginner",
    )
    featured = await service.get_featured_paths(tenant_id=1)
    assert len(featured) == 1
    assert featured[0].id == path1.id


@pytest.mark.asyncio
async def test_get_paths_by_difficulty(test_session):
    """Test filtering paths by difficulty."""
    service = LearningPathService(test_session)
    beginner = await service.create_learning_path(
        tenant_id=1,
        title="Beginner Path",
        description="Beginner",
        estimated_hours=5.0,
        difficulty_level="beginner",
    )
    await service.publish_learning_path(beginner.id)

    advanced = await service.create_learning_path(
        tenant_id=1,
        title="Advanced Path",
        description="Advanced",
        estimated_hours=20.0,
        difficulty_level="advanced",
    )
    await service.publish_learning_path(advanced.id)

    beginner_paths = await service.get_paths_by_difficulty(
        tenant_id=1, difficulty_level="beginner"
    )
    assert len(beginner_paths) == 1
    assert beginner_paths[0].difficulty_level == "beginner"


@pytest.mark.asyncio
async def test_enroll_user_in_path(test_session):
    """Test user enrollment in a path."""
    service = LearningPathService(test_session)
    path = await service.create_learning_path(
        tenant_id=1,
        title="Enrollment Path",
        description="For enrollment",
        estimated_hours=5.0,
        difficulty_level="beginner",
    )
    enrollment = await service.enroll_user(user_id=1, learning_path_id=path.id)
    assert enrollment.user_id == 1
    assert enrollment.learning_path_id == path.id
    assert enrollment.enrolled_at is not None


@pytest.mark.asyncio
async def test_check_enrollment(test_session):
    """Test checking user enrollment."""
    service = LearningPathService(test_session)
    path = await service.create_learning_path(
        tenant_id=1,
        title="Check Enrollment Path",
        description="Check enrollment",
        estimated_hours=5.0,
        difficulty_level="beginner",
    )
    await service.enroll_user(user_id=1, learning_path_id=path.id)
    enrollment = await service.check_enrollment(user_id=1, learning_path_id=path.id)
    assert enrollment is not None
    assert enrollment.user_id == 1

    no_enrollment = await service.check_enrollment(user_id=2, learning_path_id=path.id)
    assert no_enrollment is None


@pytest.mark.asyncio
async def test_create_course(test_session):
    """Test creating a course."""
    service = LearningPathService(test_session)
    path = await service.create_learning_path(
        tenant_id=1,
        title="Course Path",
        description="Path with courses",
        estimated_hours=10.0,
        difficulty_level="beginner",
    )
    course_service = CourseService(test_session)
    course = await course_service.create_course(
        learning_path_id=path.id,
        title="Python Basics",
        description="Learn Python basics",
        estimated_hours=5.0,
        order=1,
        thumbnail_url="https://example.com/python-basics.jpg",
    )
    assert course.title == "Python Basics"
    assert course.learning_path_id == path.id
    assert course.is_published is False


@pytest.mark.asyncio
async def test_list_courses_in_path(test_session):
    """Test listing courses in a path."""
    service = LearningPathService(test_session)
    path = await service.create_learning_path(
        tenant_id=1,
        title="Multi Course Path",
        description="Multiple courses",
        estimated_hours=15.0,
        difficulty_level="intermediate",
    )
    course_service = CourseService(test_session)
    await course_service.create_course(
        learning_path_id=path.id,
        title="Course 1",
        description="First course",
        estimated_hours=5.0,
        order=1,
    )
    await course_service.create_course(
        learning_path_id=path.id,
        title="Course 2",
        description="Second course",
        estimated_hours=10.0,
        order=2,
    )
    courses = await course_service.list_courses(learning_path_id=path.id)
    assert len(courses) == 2


@pytest.mark.asyncio
async def test_publish_course(test_session):
    """Test publishing a course."""
    service = LearningPathService(test_session)
    path = await service.create_learning_path(
        tenant_id=1,
        title="Publish Course Path",
        description="For publishing course",
        estimated_hours=5.0,
        difficulty_level="beginner",
    )
    course_service = CourseService(test_session)
    course = await course_service.create_course(
        learning_path_id=path.id,
        title="Publishable Course",
        description="To be published",
        estimated_hours=5.0,
        order=1,
    )
    published = await course_service.publish_course(course.id)
    assert published.is_published is True
