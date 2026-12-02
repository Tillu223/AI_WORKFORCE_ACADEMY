"""Tests for assignment repositories."""

import pytest
from datetime import datetime, timezone
from sqlalchemy import delete
from app.models.assignment import Assignment, UserAssignment, AssignmentSubmission
from app.models.learning import LearningPath, Course, Module, Lesson
from app.models.organization import Tenant
from app.repositories.assignment import (
    AssignmentRepository,
    UserAssignmentRepository,
    AssignmentSubmissionRepository,
)


@pytest.fixture
async def clean_assignments(test_session):
    """Clear assignments and related data before test, then create lesson hierarchy for both tenants."""
    # Clean up all assignment-related data
    await test_session.execute(delete(AssignmentSubmission))
    await test_session.execute(delete(UserAssignment))
    await test_session.execute(delete(Assignment))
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

    # Create lesson hierarchy for tenant 1
    learning_path = LearningPath(
        tenant_id=tenant_id,
        title="Test Path",
        created_by=user_id,
    )
    test_session.add(learning_path)
    await test_session.flush()

    course = Course(
        learning_path_id=learning_path.id,
        tenant_id=tenant_id,
        title="Test Course",
        created_by=user_id,
    )
    test_session.add(course)
    await test_session.flush()

    module = Module(
        course_id=course.id,
        tenant_id=tenant_id,
        title="Test Module",
        created_by=user_id,
    )
    test_session.add(module)
    await test_session.flush()

    lesson = Lesson(
        module_id=module.id,
        tenant_id=tenant_id,
        title="Test Lesson",
        content="Test content",
        created_by=user_id,
    )
    test_session.add(lesson)
    await test_session.flush()

    # Create lesson hierarchy for tenant 2
    lp2 = LearningPath(tenant_id=tenant2_id, title="Test Path 2", created_by=user_id)
    test_session.add(lp2)
    await test_session.flush()

    course2 = Course(learning_path_id=lp2.id, tenant_id=tenant2_id, title="Test Course 2", created_by=user_id)
    test_session.add(course2)
    await test_session.flush()

    module2 = Module(course_id=course2.id, tenant_id=tenant2_id, title="Test Module 2", created_by=user_id)
    test_session.add(module2)
    await test_session.flush()

    lesson2 = Lesson(
        module_id=module2.id,
        tenant_id=tenant2_id,
        title="Test Lesson 2",
        content="Test content",
        created_by=user_id,
    )
    test_session.add(lesson2)
    await test_session.commit()

    # Return context with generated IDs for tests to use
    return {
        "session": test_session,
        "tenant1_id": tenant_id,
        "tenant2_id": tenant2_id,
        "lesson1_id": lesson.id,
        "lesson2_id": lesson2.id,
        "user_id": user_id,
    }


@pytest.mark.asyncio
async def test_create_assignment(clean_assignments):
    """Test creating assignment."""
    ctx = clean_assignments
    repo = AssignmentRepository(ctx["session"])
    assignment_dict = {
        'title': 'Test Assignment',
        'description': 'Test',
        'lesson_id': ctx["lesson1_id"],
        'tenant_id': ctx["tenant1_id"],
        'created_by': ctx["user_id"],
    }
    result = await repo.create(assignment_dict)
    assert result.id is not None
    assert result.title == "Test Assignment"
    assert result.tenant_id == ctx["tenant1_id"]


@pytest.mark.asyncio
async def test_get_assignment(clean_assignments):
    """Test getting assignment."""
    ctx = clean_assignments
    repo = AssignmentRepository(ctx["session"])
    assignment_dict = {
        'title': 'Test',
        'lesson_id': ctx["lesson1_id"],
        'tenant_id': ctx["tenant1_id"],
        'created_by': ctx["user_id"],
    }
    created = await repo.create(assignment_dict)
    result = await repo.get(created.id)
    assert result.id == created.id


@pytest.mark.asyncio
async def test_get_published_assignments(clean_assignments):
    """Test getting published assignments."""
    ctx = clean_assignments
    repo = AssignmentRepository(ctx["session"])

    published_dict = {
        'title': 'Published',
        'lesson_id': ctx["lesson1_id"],
        'tenant_id': ctx["tenant1_id"],
        'created_by': ctx["user_id"],
        'is_published': True,
    }
    unpublished_dict = {
        'title': 'Unpublished',
        'lesson_id': ctx["lesson1_id"],
        'tenant_id': ctx["tenant1_id"],
        'created_by': ctx["user_id"],
        'is_published': False,
    }
    await repo.create(published_dict)
    await repo.create(unpublished_dict)

    result = await repo.get_published(tenant_id=ctx["tenant1_id"])
    assert len(result) == 1
    assert result[0].is_published


@pytest.mark.asyncio
async def test_get_by_tenant(clean_assignments):
    """Test getting assignments by tenant."""
    ctx = clean_assignments
    repo = AssignmentRepository(ctx["session"])

    # Create one assignment per tenant
    tenant1_assign_dict = {
        'title': 'Tenant1 Assignment',
        'lesson_id': ctx["lesson1_id"],
        'tenant_id': ctx["tenant1_id"],
        'created_by': ctx["user_id"],
    }
    tenant2_assign_dict = {
        'title': 'Tenant2 Assignment',
        'lesson_id': ctx["lesson2_id"],
        'tenant_id': ctx["tenant2_id"],
        'created_by': ctx["user_id"],
    }
    await repo.create(tenant1_assign_dict)
    await repo.create(tenant2_assign_dict)

    # Query tenant 1 - should only get tenant 1's assignment
    result = await repo.get_by_tenant(tenant_id=ctx["tenant1_id"])
    assert len(result) == 1
    assert result[0].tenant_id == ctx["tenant1_id"]
    assert result[0].title == "Tenant1 Assignment"


@pytest.mark.asyncio
async def test_user_assignment_create(clean_assignments):
    """Test creating user assignment."""
    ctx = clean_assignments
    repo = AssignmentRepository(ctx["session"])
    ua_repo = UserAssignmentRepository(ctx["session"])

    # Create assignment first
    assignment = await repo.create({
        'title': 'Test Assignment',
        'lesson_id': ctx["lesson1_id"],
        'tenant_id': ctx["tenant1_id"],
        'created_by': ctx["user_id"],
    })

    user_assign_dict = {
        'user_id': ctx["user_id"],
        'assignment_id': assignment.id,
        'tenant_id': ctx["tenant1_id"],
        'status': 'assigned',
    }
    result = await ua_repo.create(user_assign_dict)
    assert result.id is not None
    assert result.status == "assigned"


@pytest.mark.asyncio
async def test_get_by_user_assignment(clean_assignments):
    """Test getting user assignment."""
    ctx = clean_assignments
    repo = AssignmentRepository(ctx["session"])
    ua_repo = UserAssignmentRepository(ctx["session"])

    # Create assignment first
    assignment = await repo.create({
        'title': 'Test Assignment',
        'lesson_id': ctx["lesson1_id"],
        'tenant_id': ctx["tenant1_id"],
        'created_by': ctx["user_id"],
    })

    user_assign_dict = {
        'user_id': ctx["user_id"],
        'assignment_id': assignment.id,
        'tenant_id': ctx["tenant1_id"],
        'status': 'assigned',
    }
    created = await ua_repo.create(user_assign_dict)
    result = await ua_repo.get_by_user_assignment(user_id=ctx["user_id"], assignment_id=assignment.id)
    assert result.id == created.id


@pytest.mark.asyncio
async def test_get_pending_assignments(clean_assignments):
    """Test getting pending assignments."""
    ctx = clean_assignments
    repo = AssignmentRepository(ctx["session"])
    ua_repo = UserAssignmentRepository(ctx["session"])

    # Create two assignments
    assignment1 = await repo.create({
        'title': 'Assignment 1',
        'lesson_id': ctx["lesson1_id"],
        'tenant_id': ctx["tenant1_id"],
        'created_by': ctx["user_id"],
    })
    assignment2 = await repo.create({
        'title': 'Assignment 2',
        'lesson_id': ctx["lesson1_id"],
        'tenant_id': ctx["tenant1_id"],
        'created_by': ctx["user_id"],
    })

    pending_dict = {
        'user_id': ctx["user_id"],
        'assignment_id': assignment1.id,
        'tenant_id': ctx["tenant1_id"],
        'status': 'assigned',
    }
    submitted_dict = {
        'user_id': ctx["user_id"],
        'assignment_id': assignment2.id,
        'tenant_id': ctx["tenant1_id"],
        'status': 'submitted',
    }
    await ua_repo.create(pending_dict)
    await ua_repo.create(submitted_dict)

    result = await ua_repo.get_pending(user_id=ctx["user_id"], tenant_id=ctx["tenant1_id"])
    assert len(result) == 1
    assert result[0].status == "assigned"


@pytest.mark.asyncio
async def test_get_graded_assignments(clean_assignments):
    """Test getting graded assignments."""
    ctx = clean_assignments
    repo = AssignmentRepository(ctx["session"])
    ua_repo = UserAssignmentRepository(ctx["session"])

    # Create two assignments
    assignment1 = await repo.create({
        'title': 'Assignment 1',
        'lesson_id': ctx["lesson1_id"],
        'tenant_id': ctx["tenant1_id"],
        'created_by': ctx["user_id"],
    })
    assignment2 = await repo.create({
        'title': 'Assignment 2',
        'lesson_id': ctx["lesson1_id"],
        'tenant_id': ctx["tenant1_id"],
        'created_by': ctx["user_id"],
    })

    graded_dict = {
        'user_id': ctx["user_id"],
        'assignment_id': assignment1.id,
        'tenant_id': ctx["tenant1_id"],
        'status': 'graded',
        'is_graded': True,
    }
    not_graded_dict = {
        'user_id': ctx["user_id"],
        'assignment_id': assignment2.id,
        'tenant_id': ctx["tenant1_id"],
        'status': 'submitted',
        'is_graded': False,
    }
    await ua_repo.create(graded_dict)
    await ua_repo.create(not_graded_dict)

    result = await ua_repo.get_graded(user_id=ctx["user_id"], tenant_id=ctx["tenant1_id"])
    assert len(result) == 1
    assert result[0].is_graded


@pytest.mark.asyncio
async def test_create_submission(clean_assignments):
    """Test creating submission."""
    ctx = clean_assignments
    repo = AssignmentRepository(ctx["session"])
    ua_repo = UserAssignmentRepository(ctx["session"])
    sub_repo = AssignmentSubmissionRepository(ctx["session"])

    # Create assignment
    assignment = await repo.create({
        'title': 'Test Assignment',
        'lesson_id': ctx["lesson1_id"],
        'tenant_id': ctx["tenant1_id"],
        'created_by': ctx["user_id"],
    })

    # Create user assignment
    user_assignment = await ua_repo.create({
        'user_id': ctx["user_id"],
        'assignment_id': assignment.id,
        'tenant_id': ctx["tenant1_id"],
        'status': 'assigned',
    })

    # Now create submission
    submission_dict = {
        'user_assignment_id': user_assignment.id,
        'tenant_id': ctx["tenant1_id"],
        'submission_text': 'My answer',
        'submitted_at': datetime.now(timezone.utc),
    }
    result = await sub_repo.create(submission_dict)
    assert result.id is not None
    assert result.submission_text == "My answer"


@pytest.mark.asyncio
async def test_get_submission_by_user_assignment(clean_assignments):
    """Test getting submission by user assignment."""
    ctx = clean_assignments
    repo = AssignmentRepository(ctx["session"])
    ua_repo = UserAssignmentRepository(ctx["session"])
    sub_repo = AssignmentSubmissionRepository(ctx["session"])

    # Create assignment
    assignment = await repo.create({
        'title': 'Test Assignment',
        'lesson_id': ctx["lesson1_id"],
        'tenant_id': ctx["tenant1_id"],
        'created_by': ctx["user_id"],
    })

    # Create user assignment
    user_assignment = await ua_repo.create({
        'user_id': ctx["user_id"],
        'assignment_id': assignment.id,
        'tenant_id': ctx["tenant1_id"],
        'status': 'assigned',
    })

    # Create submission
    submission_dict = {
        'user_assignment_id': user_assignment.id,
        'tenant_id': ctx["tenant1_id"],
        'submission_text': 'Answer',
        'submitted_at': datetime.now(timezone.utc),
    }
    created = await sub_repo.create(submission_dict)
    result = await sub_repo.get_by_user_assignment(user_assignment_id=user_assignment.id)
    assert result.id == created.id


@pytest.mark.asyncio
async def test_get_latest_submission(clean_assignments):
    """Test getting latest submission."""
    ctx = clean_assignments
    repo = AssignmentRepository(ctx["session"])
    ua_repo = UserAssignmentRepository(ctx["session"])
    sub_repo = AssignmentSubmissionRepository(ctx["session"])

    # Create assignment
    assignment = await repo.create({
        'title': 'Test Assignment',
        'lesson_id': ctx["lesson1_id"],
        'tenant_id': ctx["tenant1_id"],
        'created_by': ctx["user_id"],
    })

    # Create user assignment
    user_assignment = await ua_repo.create({
        'user_id': ctx["user_id"],
        'assignment_id': assignment.id,
        'tenant_id': ctx["tenant1_id"],
        'status': 'assigned',
    })

    # Create two submissions with different timestamps
    sub1_dict = {
        'user_assignment_id': user_assignment.id,
        'tenant_id': ctx["tenant1_id"],
        'submission_text': 'First',
        'submitted_at': datetime(2024, 1, 1, tzinfo=timezone.utc),
    }
    sub2_dict = {
        'user_assignment_id': user_assignment.id,
        'tenant_id': ctx["tenant1_id"],
        'submission_text': 'Second',
        'submitted_at': datetime(2024, 1, 2, tzinfo=timezone.utc),
    }
    await sub_repo.create(sub1_dict)
    await sub_repo.create(sub2_dict)

    result = await sub_repo.get_latest_submission(user_assignment_id=user_assignment.id)
    assert result.submission_text == "Second"


@pytest.mark.asyncio
async def test_multi_tenant_isolation(clean_assignments):
    """Test multi-tenant isolation."""
    ctx = clean_assignments
    repo = AssignmentRepository(ctx["session"])

    # Create one assignment per tenant
    tenant1_dict = {
        'title': 'Tenant1 Assignment',
        'lesson_id': ctx["lesson1_id"],
        'tenant_id': ctx["tenant1_id"],
        'created_by': ctx["user_id"],
    }
    tenant2_dict = {
        'title': 'Tenant2 Assignment',
        'lesson_id': ctx["lesson2_id"],
        'tenant_id': ctx["tenant2_id"],
        'created_by': ctx["user_id"],
    }

    await repo.create(tenant1_dict)
    await repo.create(tenant2_dict)

    # Verify isolation - each tenant should only see their own assignment
    t1_result = await repo.get_by_tenant(tenant_id=ctx["tenant1_id"])
    t2_result = await repo.get_by_tenant(tenant_id=ctx["tenant2_id"])

    assert len(t1_result) == 1
    assert len(t2_result) == 1
    assert t1_result[0].tenant_id == ctx["tenant1_id"]
    assert t2_result[0].tenant_id == ctx["tenant2_id"]
    assert t1_result[0].title == "Tenant1 Assignment"
    assert t2_result[0].title == "Tenant2 Assignment"


@pytest.mark.asyncio
async def test_assignment_stats(clean_assignments):
    """Test getting assignment stats."""
    from app.models.user import User

    ctx = clean_assignments
    session = ctx["session"]
    repo = AssignmentRepository(session)
    ua_repo = UserAssignmentRepository(session)

    # Create additional users for this test
    user2 = User(
        tenant_id=ctx["tenant1_id"],
        email="user2@test.com",
        username="user2",
        full_name="User Two",
        password_hash="$2b$12$dummy",
        is_active=True,
    )
    user3 = User(
        tenant_id=ctx["tenant1_id"],
        email="user3@test.com",
        username="user3",
        full_name="User Three",
        password_hash="$2b$12$dummy",
        is_active=True,
    )
    session.add_all([user2, user3])
    await session.flush()

    # Create assignment
    assignment = await repo.create({
        'title': 'Test Assignment',
        'lesson_id': ctx["lesson1_id"],
        'tenant_id': ctx["tenant1_id"],
        'created_by': ctx["user_id"],
    })

    # Create user assignments with different grading states
    ua1_dict = {
        'user_id': ctx["user_id"],
        'assignment_id': assignment.id,
        'tenant_id': ctx["tenant1_id"],
        'is_graded': True,
        'score': 85,
    }
    ua2_dict = {
        'user_id': user2.id,
        'assignment_id': assignment.id,
        'tenant_id': ctx["tenant1_id"],
        'is_graded': True,
        'score': 92,
    }
    ua3_dict = {
        'user_id': user3.id,
        'assignment_id': assignment.id,
        'tenant_id': ctx["tenant1_id"],
        'is_graded': False,
        'score': None,
    }

    await ua_repo.create(ua1_dict)
    await ua_repo.create(ua2_dict)
    await ua_repo.create(ua3_dict)

    stats = await ua_repo.get_assignment_stats(assignment_id=assignment.id)
    assert stats[0] == 3  # total
    assert stats[1] == 2  # graded


@pytest.mark.asyncio
async def test_pagination(clean_assignments):
    """Test pagination."""
    ctx = clean_assignments
    repo = AssignmentRepository(ctx["session"])

    # Create 5 assignments
    for i in range(5):
        assignment_dict = {
            'title': f'Assignment {i}',
            'lesson_id': ctx["lesson1_id"],
            'tenant_id': ctx["tenant1_id"],
            'created_by': ctx["user_id"],
        }
        await repo.create(assignment_dict)

    # Test pagination
    page1 = await repo.get_by_tenant(tenant_id=ctx["tenant1_id"], skip=0, limit=2)
    page2 = await repo.get_by_tenant(tenant_id=ctx["tenant1_id"], skip=2, limit=2)

    assert len(page1) == 2
    assert len(page2) == 2
