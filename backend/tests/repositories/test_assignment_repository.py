"""Tests for assignment repositories."""

import pytest
from datetime import datetime
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.pool import StaticPool
from app.models.base import Base
from app.models.assignment import Assignment, UserAssignment, AssignmentSubmission
from app.repositories.assignment import (
    AssignmentRepository,
    UserAssignmentRepository,
    AssignmentSubmissionRepository,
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
    """Test creating assignment."""
    repo = AssignmentRepository(async_session)
    assignment = Assignment(
        title="Test Assignment",
        description="Test",
        course_id=1,
        tenant_id=1,
        created_by=1,
    )
    result = await repo.create(assignment)
    assert result.id is not None
    assert result.title == "Test Assignment"
    assert result.tenant_id == 1


@pytest.mark.asyncio
async def test_get_assignment(async_session):
    """Test getting assignment."""
    repo = AssignmentRepository(async_session)
    assignment = Assignment(
        title="Test", course_id=1, tenant_id=1, created_by=1
    )
    created = await repo.create(assignment)
    result = await repo.get(created.id)
    assert result.id == created.id


@pytest.mark.asyncio
async def test_get_published_assignments(async_session):
    """Test getting published assignments."""
    repo = AssignmentRepository(async_session)

    # Create published and unpublished
    published = Assignment(
        title="Published", course_id=1, tenant_id=1, created_by=1, is_published=True
    )
    unpublished = Assignment(
        title="Unpublished", course_id=1, tenant_id=1, created_by=1, is_published=False
    )
    await repo.create(published)
    await repo.create(unpublished)

    result = await repo.get_published(tenant_id=1)
    assert len(result) == 1
    assert result[0].is_published


@pytest.mark.asyncio
async def test_get_by_tenant(async_session):
    """Test getting assignments by tenant."""
    repo = AssignmentRepository(async_session)

    tenant1_assign = Assignment(
        title="Tenant1", course_id=1, tenant_id=1, created_by=1
    )
    tenant2_assign = Assignment(
        title="Tenant2", course_id=1, tenant_id=2, created_by=1
    )
    await repo.create(tenant1_assign)
    await repo.create(tenant2_assign)

    result = await repo.get_by_tenant(tenant_id=1)
    assert len(result) == 1
    assert result[0].tenant_id == 1


@pytest.mark.asyncio
async def test_user_assignment_create(async_session):
    """Test creating user assignment."""
    repo = UserAssignmentRepository(async_session)
    user_assign = UserAssignment(
        user_id=1, assignment_id=1, tenant_id=1, status="assigned"
    )
    result = await repo.create(user_assign)
    assert result.id is not None
    assert result.status == "assigned"


@pytest.mark.asyncio
async def test_get_by_user_assignment(async_session):
    """Test getting user assignment."""
    repo = UserAssignmentRepository(async_session)
    user_assign = UserAssignment(
        user_id=1, assignment_id=1, tenant_id=1, status="assigned"
    )
    created = await repo.create(user_assign)
    result = await repo.get_by_user_assignment(user_id=1, assignment_id=1)
    assert result.id == created.id


@pytest.mark.asyncio
async def test_get_pending_assignments(async_session):
    """Test getting pending assignments."""
    repo = UserAssignmentRepository(async_session)

    pending = UserAssignment(
        user_id=1, assignment_id=1, tenant_id=1, status="assigned"
    )
    submitted = UserAssignment(
        user_id=1, assignment_id=2, tenant_id=1, status="submitted"
    )
    await repo.create(pending)
    await repo.create(submitted)

    result = await repo.get_pending(user_id=1, tenant_id=1)
    assert len(result) == 1
    assert result[0].status == "assigned"


@pytest.mark.asyncio
async def test_get_graded_assignments(async_session):
    """Test getting graded assignments."""
    repo = UserAssignmentRepository(async_session)

    graded = UserAssignment(
        user_id=1, assignment_id=1, tenant_id=1, status="graded", is_graded=True
    )
    not_graded = UserAssignment(
        user_id=1, assignment_id=2, tenant_id=1, status="submitted", is_graded=False
    )
    await repo.create(graded)
    await repo.create(not_graded)

    result = await repo.get_graded(user_id=1, tenant_id=1)
    assert len(result) == 1
    assert result[0].is_graded


@pytest.mark.asyncio
async def test_submission_create(async_session):
    """Test creating submission."""
    repo = AssignmentSubmissionRepository(async_session)
    submission = AssignmentSubmission(
        user_assignment_id=1,
        tenant_id=1,
        submission_text="My answer",
        submitted_at=datetime.utcnow(),
    )
    result = await repo.create(submission)
    assert result.id is not None
    assert result.submission_text == "My answer"


@pytest.mark.asyncio
async def test_get_submission_by_user_assignment(async_session):
    """Test getting submission by user assignment."""
    repo = AssignmentSubmissionRepository(async_session)
    submission = AssignmentSubmission(
        user_assignment_id=1,
        tenant_id=1,
        submission_text="Answer",
        submitted_at=datetime.utcnow(),
    )
    created = await repo.create(submission)
    result = await repo.get_by_user_assignment(user_assignment_id=1)
    assert result.id == created.id


@pytest.mark.asyncio
async def test_get_latest_submission(async_session):
    """Test getting latest submission."""
    repo = AssignmentSubmissionRepository(async_session)

    sub1 = AssignmentSubmission(
        user_assignment_id=1,
        tenant_id=1,
        submission_text="First",
        submitted_at=datetime(2024, 1, 1),
    )
    sub2 = AssignmentSubmission(
        user_assignment_id=1,
        tenant_id=1,
        submission_text="Second",
        submitted_at=datetime(2024, 1, 2),
    )
    await repo.create(sub1)
    await repo.create(sub2)

    result = await repo.get_latest_submission(user_assignment_id=1)
    assert result.submission_text == "Second"


@pytest.mark.asyncio
async def test_multi_tenant_isolation(async_session):
    """Test multi-tenant isolation."""
    repo = AssignmentRepository(async_session)

    # Create assignments for different tenants
    tenant1 = Assignment(title="T1", course_id=1, tenant_id=1, created_by=1)
    tenant2 = Assignment(title="T2", course_id=1, tenant_id=2, created_by=1)

    await repo.create(tenant1)
    await repo.create(tenant2)

    # Verify isolation
    t1_result = await repo.get_by_tenant(tenant_id=1)
    t2_result = await repo.get_by_tenant(tenant_id=2)

    assert len(t1_result) == 1
    assert len(t2_result) == 1
    assert t1_result[0].tenant_id == 1
    assert t2_result[0].tenant_id == 2


@pytest.mark.asyncio
async def test_assignment_stats(async_session):
    """Test getting assignment stats."""
    repo = UserAssignmentRepository(async_session)

    # Create submissions with different scores
    ua1 = UserAssignment(
        user_id=1, assignment_id=1, tenant_id=1, is_graded=True, score=85
    )
    ua2 = UserAssignment(
        user_id=2, assignment_id=1, tenant_id=1, is_graded=True, score=92
    )
    ua3 = UserAssignment(
        user_id=3, assignment_id=1, tenant_id=1, is_graded=False, score=None
    )

    await repo.create(ua1)
    await repo.create(ua2)
    await repo.create(ua3)

    stats = await repo.get_assignment_stats(assignment_id=1)
    assert stats[0] == 3  # total
    assert stats[1] == 2  # graded


@pytest.mark.asyncio
async def test_pagination(async_session):
    """Test pagination."""
    repo = AssignmentRepository(async_session)

    # Create 5 assignments
    for i in range(5):
        assignment = Assignment(
            title=f"Assignment {i}", course_id=1, tenant_id=1, created_by=1
        )
        await repo.create(assignment)

    # Test pagination
    page1 = await repo.get_by_tenant(tenant_id=1, skip=0, limit=2)
    page2 = await repo.get_by_tenant(tenant_id=1, skip=2, limit=2)

    assert len(page1) == 2
    assert len(page2) == 2
