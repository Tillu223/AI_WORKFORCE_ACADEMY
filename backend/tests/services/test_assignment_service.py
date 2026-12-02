"""Tests for assignment service."""

import pytest
from datetime import datetime, timedelta
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.pool import StaticPool
from app.models.base import Base
from app.models.assignment import Assignment, UserAssignment, AssignmentSubmission
from app.services.assignment import AssignmentService
from app.schemas.assignment import (
    AssignmentCreate,
    AssignmentUpdate,
    SubmissionCreate,
    SubmissionGradeRequest,
)


@pytest.fixture
async def async_session():
    """Create in-memory database session."""
    engine = create_async_engine(
        "sqlite+aiosqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async_session_local = AsyncSession(engine, expire_on_commit=False)
    yield async_session_local
    await async_session_local.close()


@pytest.mark.asyncio
async def test_create_assignment(async_session):
    """Test creating assignment via service."""
    service = AssignmentService(async_session)
    create_data = AssignmentCreate(
        title="New Assignment",
        description="Test assignment",
        course_id=1,
        max_points=100,
    )
    result = await service.create_assignment(
        tenant_id=1, created_by=1, data=create_data
    )
    assert result.title == "New Assignment"
    assert result.tenant_id == 1
    assert result.is_published == False


@pytest.mark.asyncio
async def test_publish_assignment(async_session):
    """Test publishing assignment."""
    service = AssignmentService(async_session)
    create_data = AssignmentCreate(
        title="Assignment", description="Test", course_id=1, max_points=100
    )
    assignment = await service.create_assignment(
        tenant_id=1, created_by=1, data=create_data
    )

    result = await service.publish_assignment(assignment.id)
    assert result.is_published == True


@pytest.mark.asyncio
async def test_update_assignment(async_session):
    """Test updating assignment."""
    service = AssignmentService(async_session)
    create_data = AssignmentCreate(
        title="Original", description="Orig", course_id=1, max_points=100
    )
    assignment = await service.create_assignment(
        tenant_id=1, created_by=1, data=create_data
    )

    update_data = AssignmentUpdate(title="Updated")
    result = await service.update_assignment(assignment.id, update_data)
    assert result.title == "Updated"


@pytest.mark.asyncio
async def test_assign_to_user(async_session):
    """Test assigning assignment to user."""
    service = AssignmentService(async_session)
    create_data = AssignmentCreate(
        title="Assignment", description="Test", course_id=1, max_points=100
    )
    assignment = await service.create_assignment(
        tenant_id=1, created_by=1, data=create_data
    )

    result = await service.assign_to_user(
        tenant_id=1, user_id=1, assignment_id=assignment.id
    )
    assert result.user_id == 1
    assert result.assignment_id == assignment.id
    assert result.status == "assigned"


@pytest.mark.asyncio
async def test_assign_duplicate_prevention(async_session):
    """Test that duplicate assignments are prevented."""
    service = AssignmentService(async_session)
    create_data = AssignmentCreate(
        title="Assignment", description="Test", course_id=1, max_points=100
    )
    assignment = await service.create_assignment(
        tenant_id=1, created_by=1, data=create_data
    )

    result1 = await service.assign_to_user(
        tenant_id=1, user_id=1, assignment_id=assignment.id
    )
    result2 = await service.assign_to_user(
        tenant_id=1, user_id=1, assignment_id=assignment.id
    )

    assert result1.id == result2.id


@pytest.mark.asyncio
async def test_submit_assignment(async_session):
    """Test submitting assignment."""
    service = AssignmentService(async_session)

    # Create and assign
    create_data = AssignmentCreate(
        title="Assignment",
        description="Test",
        course_id=1,
        max_points=100,
        allow_late_submission=True,
    )
    assignment = await service.create_assignment(
        tenant_id=1, created_by=1, data=create_data
    )
    user_assign = await service.assign_to_user(
        tenant_id=1, user_id=1, assignment_id=assignment.id
    )

    # Submit
    submission_data = SubmissionCreate(
        user_id=1,
        assignment_id=assignment.id,
        submission_text="My answer",
    )
    result = await service.submit_assignment(1, assignment.id, submission_data)
    assert result.is_submitted == True
    assert result.status == "submitted"


@pytest.mark.asyncio
async def test_grade_submission(async_session):
    """Test grading submission."""
    service = AssignmentService(async_session)

    # Setup
    create_data = AssignmentCreate(
        title="Assignment",
        description="Test",
        course_id=1,
        max_points=100,
        late_penalty_percent=0,
    )
    assignment = await service.create_assignment(
        tenant_id=1, created_by=1, data=create_data
    )
    user_assign = await service.assign_to_user(
        tenant_id=1, user_id=1, assignment_id=assignment.id
    )

    # Grade
    grade_data = SubmissionGradeRequest(score=85, feedback="Good work")
    result = await service.grade_submission(
        user_id=1, assignment_id=assignment.id, grader_id=2, grade_data=grade_data
    )

    assert result.is_graded == True
    assert result.score == 85
    assert result.feedback == "Good work"
    assert result.graded_by == 2


@pytest.mark.asyncio
async def test_late_penalty_calculation(async_session):
    """Test late submission penalty."""
    service = AssignmentService(async_session)

    # Create assignment with late penalty
    create_data = AssignmentCreate(
        title="Assignment",
        description="Test",
        course_id=1,
        max_points=100,
        due_date=datetime.utcnow() - timedelta(days=1),
        late_penalty_percent=10,
        allow_late_submission=True,
    )
    assignment = await service.create_assignment(
        tenant_id=1, created_by=1, data=create_data
    )
    user_assign = await service.assign_to_user(
        tenant_id=1, user_id=1, assignment_id=assignment.id
    )

    # Mark as submitted (late)
    user_assign.submitted_at = datetime.utcnow()
    await async_session.commit()

    # Grade
    grade_data = SubmissionGradeRequest(score=100, feedback="")
    result = await service.grade_submission(
        user_id=1, assignment_id=assignment.id, grader_id=2, grade_data=grade_data
    )

    # Score should be 90 (100 - 10% penalty)
    assert result.score == 90


@pytest.mark.asyncio
async def test_get_user_assignments(async_session):
    """Test getting user's assignments."""
    service = AssignmentService(async_session)

    # Create multiple assignments
    for i in range(3):
        create_data = AssignmentCreate(
            title=f"Assignment {i}",
            description="Test",
            course_id=1,
            max_points=100,
        )
        assignment = await service.create_assignment(
            tenant_id=1, created_by=1, data=create_data
        )
        await service.assign_to_user(
            tenant_id=1, user_id=1, assignment_id=assignment.id
        )

    result = await service.get_user_assignments(user_id=1, tenant_id=1)
    assert len(result) == 3


@pytest.mark.asyncio
async def test_get_pending_assignments(async_session):
    """Test getting pending assignments."""
    service = AssignmentService(async_session)

    # Create and assign 2 assignments
    create_data = AssignmentCreate(
        title="Assignment", description="Test", course_id=1, max_points=100
    )
    assign1 = await service.create_assignment(
        tenant_id=1, created_by=1, data=create_data
    )
    assign2 = await service.create_assignment(
        tenant_id=1, created_by=1, data=create_data
    )

    await service.assign_to_user(tenant_id=1, user_id=1, assignment_id=assign1.id)
    await service.assign_to_user(tenant_id=1, user_id=1, assignment_id=assign2.id)

    # Submit one
    submission_data = SubmissionCreate(
        user_id=1, assignment_id=assign1.id, submission_text="Answer"
    )
    await service.submit_assignment(1, assign1.id, submission_data)

    # Check pending (should be 1)
    result = await service.get_user_pending_assignments(user_id=1, tenant_id=1)
    assert len(result) == 1


@pytest.mark.asyncio
async def test_assignment_stats(async_session):
    """Test getting assignment statistics."""
    service = AssignmentService(async_session)

    # Create assignment
    create_data = AssignmentCreate(
        title="Assignment", description="Test", course_id=1, max_points=100
    )
    assignment = await service.create_assignment(
        tenant_id=1, created_by=1, data=create_data
    )

    # Assign and grade for 3 users
    for i in range(3):
        await service.assign_to_user(
            tenant_id=1, user_id=i, assignment_id=assignment.id
        )
        grade_data = SubmissionGradeRequest(score=75 + i * 5)
        await service.grade_submission(
            user_id=i,
            assignment_id=assignment.id,
            grader_id=1,
            grade_data=grade_data,
        )

    stats = await service.get_assignment_stats(assignment.id)
    assert stats[0] == 3  # total submissions
    assert stats[1] == 3  # graded


@pytest.mark.asyncio
async def test_delete_assignment(async_session):
    """Test deleting assignment."""
    service = AssignmentService(async_session)
    create_data = AssignmentCreate(
        title="Assignment", description="Test", course_id=1, max_points=100
    )
    assignment = await service.create_assignment(
        tenant_id=1, created_by=1, data=create_data
    )

    result = await service.delete_assignment(assignment.id)
    assert result == True

    # Verify it's deleted
    check = await service.get_assignment(assignment.id)
    assert check is None


@pytest.mark.asyncio
async def test_get_published_assignments(async_session):
    """Test getting published assignments."""
    service = AssignmentService(async_session)

    # Create published and unpublished
    create_data = AssignmentCreate(
        title="Assignment", description="Test", course_id=1, max_points=100
    )
    assign1 = await service.create_assignment(
        tenant_id=1, created_by=1, data=create_data
    )
    assign2 = await service.create_assignment(
        tenant_id=1, created_by=1, data=create_data
    )

    await service.publish_assignment(assign1.id)

    result = await service.get_published_assignments(tenant_id=1)
    assert len(result) == 1
    assert result[0].is_published
