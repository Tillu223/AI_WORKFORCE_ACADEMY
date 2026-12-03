"""
Phase 7.9.2, 7.9.3, 7.9.4 Final Verification Tests

This module verifies the critical areas for:
- 7.9.2: Assignment Submission History
- 7.9.3: Assessment Results History
- 7.9.4: Course Progress Tracking
"""

import pytest
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy import select, text

from app.database import Base
from app.models.organization import Organization, Tenant
from app.models.user import User
from app.models.learning import LearningPath, Course, Module, Lesson
from app.models.assignment import Assignment, UserAssignment, AssignmentSubmission
from app.models.assessment import Assessment, AssessmentQuestion, UserAssessment
from app.models.progress import LessonProgress
from app.models.enrollment import CourseEnrollment
from app.services.assignment import AssignmentService
from app.services.assessment import AssessmentService
from app.services.progress import ProgressService


# ============================================================================
# PHASE 7.9.2: ASSIGNMENT SUBMISSION HISTORY
# ============================================================================

@pytest.mark.asyncio
async def test_assignment_submission_tables_exist():
    """Verify assignment submission tables are created with correct schema."""
    engine = create_async_engine("sqlite+aiosqlite:///:memory:")

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

        result = await conn.execute(text(
            "SELECT name FROM sqlite_master WHERE type='table' AND name='assignment_submission'"
        ))
        assert result.fetchone() is not None, "assignment_submission table not created"

        result = await conn.execute(text("PRAGMA table_info(assignment_submission)"))
        columns = {row[1] for row in result.fetchall()}
        required_cols = {'id', 'user_assignment_id', 'tenant_id', 'submitted_at'}
        assert required_cols.issubset(columns), f"Missing columns: {required_cols - columns}"

    await engine.dispose()


@pytest.mark.asyncio
async def test_assignment_submission_history_persists():
    """Verify assignment submission history persists across sessions."""
    engine = create_async_engine("sqlite+aiosqlite:///:memory:")

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    session_factory = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

    async with session_factory() as session1:
        org = Organization(name="Assignment Test Org", is_active=True)
        session1.add(org)
        await session1.flush()

        tenant = Tenant(organization_id=org.id, name="Assignment Tenant", slug="assignment", is_active=True)
        session1.add(tenant)
        await session1.flush()

        user = User(
            tenant_id=tenant.id, email="assign@test.com", username="assignuser",
            full_name="Assignment User", password_hash="hash", is_active=True
        )
        session1.add(user)
        await session1.flush()

        lp = LearningPath(
            tenant_id=tenant.id, title="Assignment LP", description="Test",
            difficulty_level="beginner", estimated_hours=10, is_published=True
        )
        session1.add(lp)
        await session1.flush()

        course = Course(
            learning_path_id=lp.id, tenant_id=tenant.id, title="Assignment Course",
            description="Test", order=1, estimated_hours=5, is_published=True
        )
        session1.add(course)
        await session1.flush()

        module = Module(
            course_id=course.id, tenant_id=tenant.id, title="Test Module",
            description="Test", order=1
        )
        session1.add(module)
        await session1.flush()

        lesson = Lesson(
            module_id=module.id, tenant_id=tenant.id, title="Test Lesson",
            content="Content", content_type="text", order=1, estimated_minutes=10
        )
        session1.add(lesson)
        await session1.flush()

        assignment = Assignment(
            tenant_id=tenant.id, lesson_id=lesson.id, title="Test Assignment",
            description="Test", instructions="Do the thing", max_score=100,
            is_published=True, created_by=user.id
        )
        session1.add(assignment)
        await session1.flush()

        user_assignment = UserAssignment(
            tenant_id=tenant.id, user_id=user.id, assignment_id=assignment.id,
            status="assigned"
        )
        session1.add(user_assignment)
        await session1.flush()

        submission = AssignmentSubmission(
            user_assignment_id=user_assignment.id, tenant_id=tenant.id,
            submission_text="My submission", submitted_at=datetime.utcnow()
        )
        session1.add(submission)
        await session1.commit()

        saved_submission_id = submission.id
        saved_tenant_id = tenant.id

    async with session_factory() as session2:
        result = await session2.execute(
            select(AssignmentSubmission).where(AssignmentSubmission.id == saved_submission_id)
        )
        retrieved = result.scalar_one_or_none()

        assert retrieved is not None, "Submission not persisted"
        assert retrieved.tenant_id == saved_tenant_id, "Tenant ID mismatch"
        assert retrieved.submission_text == "My submission", "Submission text mismatch"

    await engine.dispose()


@pytest.mark.asyncio
async def test_assignment_submission_history_service(test_session: AsyncSession):
    """Verify assignment submission history service returns correct data."""
    result = await test_session.execute(select(Tenant).limit(1))
    tenant = result.scalar_one()

    user = User(
        tenant_id=tenant.id, email="assign-svc@test.com", username="assignsvc",
        full_name="Assign Svc User", password_hash="hash", is_active=True
    )
    test_session.add(user)
    await test_session.flush()

    lp = LearningPath(
        tenant_id=tenant.id, title="Assign Svc LP", description="Test",
        difficulty_level="beginner", estimated_hours=10, is_published=True
    )
    test_session.add(lp)
    await test_session.flush()

    course = Course(
        learning_path_id=lp.id, tenant_id=tenant.id, title="Assign Svc Course",
        description="Test", order=1, estimated_hours=5, is_published=True
    )
    test_session.add(course)
    await test_session.flush()

    module = Module(
        course_id=course.id, tenant_id=tenant.id, title="Test Module",
        description="Test", order=1
    )
    test_session.add(module)
    await test_session.flush()

    lesson = Lesson(
        module_id=module.id, tenant_id=tenant.id, title="Test Lesson",
        content="Content", content_type="text", order=1, estimated_minutes=10
    )
    test_session.add(lesson)
    await test_session.flush()

    assignment = Assignment(
        tenant_id=tenant.id, lesson_id=lesson.id, title="Assign Svc Assignment",
        description="Test", instructions="Instructions", max_score=100,
        is_published=True, created_by=user.id
    )
    test_session.add(assignment)
    await test_session.flush()

    user_assignment = UserAssignment(
        tenant_id=tenant.id, user_id=user.id, assignment_id=assignment.id,
        status="submitted", is_submitted=True, submitted_at=datetime.utcnow()
    )
    test_session.add(user_assignment)
    await test_session.flush()

    submission1 = AssignmentSubmission(
        user_assignment_id=user_assignment.id, tenant_id=tenant.id,
        submission_text="First attempt", submitted_at=datetime.utcnow()
    )
    test_session.add(submission1)

    submission2 = AssignmentSubmission(
        user_assignment_id=user_assignment.id, tenant_id=tenant.id,
        submission_text="Second attempt", submitted_at=datetime.utcnow()
    )
    test_session.add(submission2)
    await test_session.commit()

    service = AssignmentService(test_session)
    history = await service.get_user_submission_history(user)

    assert len(history) >= 1, "Should return at least one assignment"
    for item in history:
        if item["assignment_id"] == assignment.id:
            assert item["submission_count"] == 2, "Should have 2 submissions"
            break


# ============================================================================
# PHASE 7.9.3: ASSESSMENT RESULTS HISTORY
# ============================================================================

@pytest.mark.asyncio
async def test_user_assessment_table_exists():
    """Verify user_assessment table exists with correct schema."""
    engine = create_async_engine("sqlite+aiosqlite:///:memory:")

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

        result = await conn.execute(text(
            "SELECT name FROM sqlite_master WHERE type='table' AND name='user_assessment'"
        ))
        assert result.fetchone() is not None, "user_assessment table not created"

        result = await conn.execute(text("PRAGMA table_info(user_assessment)"))
        columns = {row[1] for row in result.fetchall()}
        required_cols = {'id', 'user_id', 'assessment_id', 'score', 'is_passed'}
        assert required_cols.issubset(columns), f"Missing columns: {required_cols - columns}"

    await engine.dispose()


@pytest.mark.asyncio
async def test_assessment_results_persist():
    """Verify assessment results persist across sessions."""
    engine = create_async_engine("sqlite+aiosqlite:///:memory:")

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    session_factory = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

    async with session_factory() as session1:
        org = Organization(name="Assessment Test Org", is_active=True)
        session1.add(org)
        await session1.flush()

        tenant = Tenant(organization_id=org.id, name="Assessment Tenant", slug="assess", is_active=True)
        session1.add(tenant)
        await session1.flush()

        user = User(
            tenant_id=tenant.id, email="assess@test.com", username="assessuser",
            full_name="Assessment User", password_hash="hash", is_active=True
        )
        session1.add(user)
        await session1.flush()

        lp = LearningPath(
            tenant_id=tenant.id, title="Assessment LP", description="Test",
            difficulty_level="beginner", estimated_hours=10, is_published=True
        )
        session1.add(lp)
        await session1.flush()

        course = Course(
            learning_path_id=lp.id, tenant_id=tenant.id, title="Assessment Course",
            description="Test", order=1, estimated_hours=5, is_published=True
        )
        session1.add(course)
        await session1.flush()

        module = Module(
            course_id=course.id, tenant_id=tenant.id, title="Test Module",
            description="Test", order=1
        )
        session1.add(module)
        await session1.flush()

        lesson = Lesson(
            module_id=module.id, tenant_id=tenant.id, title="Test Lesson",
            content="Content", content_type="text", order=1, estimated_minutes=10
        )
        session1.add(lesson)
        await session1.flush()

        assessment = Assessment(
            tenant_id=tenant.id, lesson_id=lesson.id, title="Test Assessment",
            description="Test", passing_score=70, total_questions=10,
            is_published=True
        )
        session1.add(assessment)
        await session1.flush()

        user_assessment = UserAssessment(
            tenant_id=tenant.id, user_id=user.id, assessment_id=assessment.id,
            score=85, max_score=100, percentage=85.0, is_passed=True,
            started_at=datetime.utcnow(), completed_at=datetime.utcnow()
        )
        session1.add(user_assessment)
        await session1.commit()

        saved_id = user_assessment.id

    async with session_factory() as session2:
        result = await session2.execute(
            select(UserAssessment).where(UserAssessment.id == saved_id)
        )
        retrieved = result.scalar_one_or_none()

        assert retrieved is not None, "Assessment result not persisted"
        assert retrieved.score == 85, "Score mismatch"
        assert retrieved.is_passed == True, "Pass status mismatch"

    await engine.dispose()


@pytest.mark.asyncio
async def test_assessment_history_service(test_session: AsyncSession):
    """Verify assessment history service returns correct data."""
    result = await test_session.execute(select(Tenant).limit(1))
    tenant = result.scalar_one()

    user = User(
        tenant_id=tenant.id, email="assess-svc@test.com", username="assesssvc",
        full_name="Assess Svc User", password_hash="hash", is_active=True
    )
    test_session.add(user)
    await test_session.flush()

    lp = LearningPath(
        tenant_id=tenant.id, title="Assess Svc LP", description="Test",
        difficulty_level="beginner", estimated_hours=10, is_published=True
    )
    test_session.add(lp)
    await test_session.flush()

    course = Course(
        learning_path_id=lp.id, tenant_id=tenant.id, title="Assess Svc Course",
        description="Test", order=1, estimated_hours=5, is_published=True
    )
    test_session.add(course)
    await test_session.flush()

    module = Module(
        course_id=course.id, tenant_id=tenant.id, title="Test Module",
        description="Test", order=1
    )
    test_session.add(module)
    await test_session.flush()

    lesson = Lesson(
        module_id=module.id, tenant_id=tenant.id, title="Test Lesson",
        content="Content", content_type="text", order=1, estimated_minutes=10
    )
    test_session.add(lesson)
    await test_session.flush()

    assessment = Assessment(
        tenant_id=tenant.id, lesson_id=lesson.id, title="Assess Svc Assessment",
        description="Test", passing_score=70, total_questions=10,
        is_published=True
    )
    test_session.add(assessment)
    await test_session.flush()

    attempt1 = UserAssessment(
        tenant_id=tenant.id, user_id=user.id, assessment_id=assessment.id,
        score=60, max_score=100, percentage=60.0, is_passed=False,
        started_at=datetime.utcnow(), completed_at=datetime.utcnow()
    )
    test_session.add(attempt1)

    attempt2 = UserAssessment(
        tenant_id=tenant.id, user_id=user.id, assessment_id=assessment.id,
        score=85, max_score=100, percentage=85.0, is_passed=True,
        started_at=datetime.utcnow(), completed_at=datetime.utcnow()
    )
    test_session.add(attempt2)
    await test_session.commit()

    service = AssessmentService(test_session)
    history = await service.get_user_assessment_history(user)

    assert len(history) >= 1, "Should return at least one assessment"
    for item in history:
        if item["assessment_id"] == assessment.id:
            assert item["total_attempts"] == 2, "Should have 2 attempts"
            assert item["is_passed"] == True, "Should be marked as passed"
            assert item["best_score"] == 85, "Best score should be 85"
            break


# ============================================================================
# PHASE 7.9.4: COURSE PROGRESS TRACKING
# ============================================================================

@pytest.mark.asyncio
async def test_lesson_progress_table_exists():
    """Verify lesson_progress table is created with correct schema."""
    engine = create_async_engine("sqlite+aiosqlite:///:memory:")

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

        result = await conn.execute(text(
            "SELECT name FROM sqlite_master WHERE type='table' AND name='lesson_progress'"
        ))
        assert result.fetchone() is not None, "lesson_progress table not created"

        result = await conn.execute(text("PRAGMA table_info(lesson_progress)"))
        columns = {row[1] for row in result.fetchall()}
        required_cols = {'id', 'tenant_id', 'user_id', 'lesson_id', 'course_id', 'is_completed'}
        assert required_cols.issubset(columns), f"Missing columns: {required_cols - columns}"

    await engine.dispose()


@pytest.mark.asyncio
async def test_lesson_progress_unique_constraint():
    """Verify unique constraint on (user_id, lesson_id)."""
    engine = create_async_engine("sqlite+aiosqlite:///:memory:")

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

        result = await conn.execute(text("PRAGMA index_list(lesson_progress)"))
        indexes = result.fetchall()
        has_unique = any(idx[2] == 1 for idx in indexes)
        assert has_unique, "lesson_progress missing unique constraint"

    await engine.dispose()


@pytest.mark.asyncio
async def test_lesson_progress_persistence():
    """Verify lesson progress persists across sessions."""
    engine = create_async_engine("sqlite+aiosqlite:///:memory:")

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    session_factory = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

    async with session_factory() as session1:
        org = Organization(name="Progress Test Org", is_active=True)
        session1.add(org)
        await session1.flush()

        tenant = Tenant(organization_id=org.id, name="Progress Tenant", slug="progress", is_active=True)
        session1.add(tenant)
        await session1.flush()

        user = User(
            tenant_id=tenant.id, email="progress@test.com", username="progressuser",
            full_name="Progress User", password_hash="hash", is_active=True
        )
        session1.add(user)
        await session1.flush()

        lp = LearningPath(
            tenant_id=tenant.id, title="Progress LP", description="Test",
            difficulty_level="beginner", estimated_hours=10, is_published=True
        )
        session1.add(lp)
        await session1.flush()

        course = Course(
            learning_path_id=lp.id, tenant_id=tenant.id, title="Progress Course",
            description="Test", order=1, estimated_hours=5, is_published=True
        )
        session1.add(course)
        await session1.flush()

        module = Module(
            course_id=course.id, tenant_id=tenant.id, title="Progress Module",
            description="Test", order=1
        )
        session1.add(module)
        await session1.flush()

        lesson = Lesson(
            module_id=module.id, tenant_id=tenant.id, title="Progress Lesson",
            content="Test content", content_type="text", order=1, estimated_minutes=10
        )
        session1.add(lesson)
        await session1.flush()

        progress = LessonProgress(
            tenant_id=tenant.id, user_id=user.id, lesson_id=lesson.id,
            course_id=course.id, is_completed=True, completed_at=datetime.utcnow()
        )
        session1.add(progress)
        await session1.commit()

        saved_progress_id = progress.id

    async with session_factory() as session2:
        result = await session2.execute(
            select(LessonProgress).where(LessonProgress.id == saved_progress_id)
        )
        retrieved = result.scalar_one_or_none()

        assert retrieved is not None, "Progress not persisted"
        assert retrieved.is_completed == True, "Completion status mismatch"

    await engine.dispose()


@pytest.mark.asyncio
async def test_progress_service_mark_complete(test_session: AsyncSession):
    """Verify progress service can mark lesson as complete."""
    result = await test_session.execute(select(Tenant).limit(1))
    tenant = result.scalar_one()

    user = User(
        tenant_id=tenant.id, email="prog-svc@test.com", username="progsvc",
        full_name="Prog Svc User", password_hash="hash", is_active=True
    )
    test_session.add(user)
    await test_session.flush()

    lp = LearningPath(
        tenant_id=tenant.id, title="Prog Svc LP", description="Test",
        difficulty_level="beginner", estimated_hours=10, is_published=True
    )
    test_session.add(lp)
    await test_session.flush()

    course = Course(
        learning_path_id=lp.id, tenant_id=tenant.id, title="Prog Svc Course",
        description="Test", order=1, estimated_hours=5, is_published=True
    )
    test_session.add(course)
    await test_session.flush()

    module = Module(
        course_id=course.id, tenant_id=tenant.id, title="Prog Svc Module",
        description="Test", order=1
    )
    test_session.add(module)
    await test_session.flush()

    lesson = Lesson(
        module_id=module.id, tenant_id=tenant.id, title="Prog Svc Lesson",
        content="Test content", content_type="text", order=1, estimated_minutes=10
    )
    test_session.add(lesson)
    await test_session.commit()

    service = ProgressService(test_session)
    progress = await service.mark_lesson_complete(user, lesson.id)

    assert progress is not None, "Should return progress"
    assert progress.is_completed == True, "Should be marked complete"
    assert progress.completed_at is not None, "Should have completion timestamp"
    assert progress.tenant_id == user.tenant_id, "Tenant ID should match user's tenant"


@pytest.mark.asyncio
async def test_progress_service_course_progress():
    """Verify progress service calculates course progress correctly."""
    engine = create_async_engine("sqlite+aiosqlite:///:memory:")

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    session_factory = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

    async with session_factory() as session:
        org = Organization(name="Course Prog Org", is_active=True)
        session.add(org)
        await session.flush()

        tenant = Tenant(organization_id=org.id, name="Course Prog Tenant", slug="courseprog", is_active=True)
        session.add(tenant)
        await session.flush()

        user = User(
            tenant_id=tenant.id, email="course-prog@test.com", username="courseprog",
            full_name="Course Prog User", password_hash="hash", is_active=True
        )
        session.add(user)
        await session.flush()

        lp = LearningPath(
            tenant_id=tenant.id, title="Course Prog LP", description="Test",
            difficulty_level="beginner", estimated_hours=10, is_published=True
        )
        session.add(lp)
        await session.flush()

        course = Course(
            learning_path_id=lp.id, tenant_id=tenant.id, title="Course Prog Course",
            description="Test", order=1, estimated_hours=5, is_published=True
        )
        session.add(course)
        await session.flush()

        module = Module(
            course_id=course.id, tenant_id=tenant.id, title="Course Prog Module",
            description="Test", order=1
        )
        session.add(module)
        await session.flush()

        lesson1 = Lesson(
            module_id=module.id, tenant_id=tenant.id, title="Lesson 1",
            content="Content 1", content_type="text", order=1, estimated_minutes=10
        )
        lesson2 = Lesson(
            module_id=module.id, tenant_id=tenant.id, title="Lesson 2",
            content="Content 2", content_type="text", order=2, estimated_minutes=10
        )
        session.add_all([lesson1, lesson2])
        await session.flush()

        progress1 = LessonProgress(
            tenant_id=tenant.id, user_id=user.id, lesson_id=lesson1.id,
            course_id=course.id, is_completed=True, completed_at=datetime.utcnow()
        )
        session.add(progress1)
        await session.commit()

        service = ProgressService(session)
        course_progress = await service.get_course_progress(user, course.id)

        assert course_progress["total_lessons"] == 2, "Should have 2 lessons"
        assert course_progress["completed_lessons"] == 1, "Should have 1 completed"
        assert course_progress["progress_percentage"] == 50.0, "Should be 50% complete"

    await engine.dispose()


@pytest.mark.asyncio
async def test_cross_tenant_progress_rejected():
    """Verify progress tracking rejects cross-tenant access."""
    engine = create_async_engine("sqlite+aiosqlite:///:memory:")

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    session_factory = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

    async with session_factory() as session:
        org = Organization(name="Cross Tenant Org", is_active=True)
        session.add(org)
        await session.flush()

        tenant1 = Tenant(organization_id=org.id, name="Tenant 1", slug="tenant1-prog", is_active=True)
        tenant2 = Tenant(organization_id=org.id, name="Tenant 2", slug="tenant2-prog", is_active=True)
        session.add_all([tenant1, tenant2])
        await session.flush()

        user = User(
            tenant_id=tenant1.id, email="cross-prog@test.com", username="crossprog",
            full_name="Cross Prog User", password_hash="hash", is_active=True
        )
        session.add(user)
        await session.flush()

        lp = LearningPath(
            tenant_id=tenant2.id, title="Other Tenant LP", description="Test",
            difficulty_level="beginner", estimated_hours=10, is_published=True
        )
        session.add(lp)
        await session.flush()

        course = Course(
            learning_path_id=lp.id, tenant_id=tenant2.id, title="Other Tenant Course",
            description="Test", order=1, estimated_hours=5, is_published=True
        )
        session.add(course)
        await session.flush()

        module = Module(
            course_id=course.id, tenant_id=tenant2.id, title="Other Tenant Module",
            description="Test", order=1
        )
        session.add(module)
        await session.flush()

        lesson = Lesson(
            module_id=module.id, tenant_id=tenant2.id, title="Other Tenant Lesson",
            content="Content", content_type="text", order=1, estimated_minutes=10
        )
        session.add(lesson)
        await session.commit()

        service = ProgressService(session)

        with pytest.raises(PermissionError) as exc_info:
            await service.mark_lesson_complete(user, lesson.id)

        assert "tenant" in str(exc_info.value).lower(), "Should mention tenant in error"

    await engine.dispose()


# ============================================================================
# INTEGRATION TESTS: VERIFY ALL PHASES WORK TOGETHER
# ============================================================================

@pytest.mark.asyncio
async def test_full_learning_journey_tracking():
    """Integration test: Track a user's complete learning journey."""
    engine = create_async_engine("sqlite+aiosqlite:///:memory:")

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    session_factory = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

    async with session_factory() as session:
        org = Organization(name="Journey Org", is_active=True)
        session.add(org)
        await session.flush()

        tenant = Tenant(organization_id=org.id, name="Journey Tenant", slug="journey", is_active=True)
        session.add(tenant)
        await session.flush()

        user = User(
            tenant_id=tenant.id, email="journey@test.com", username="journeyuser",
            full_name="Journey User", password_hash="hash", is_active=True
        )
        session.add(user)
        await session.flush()

        lp = LearningPath(
            tenant_id=tenant.id, title="Journey LP", description="Test",
            difficulty_level="beginner", estimated_hours=10, is_published=True
        )
        session.add(lp)
        await session.flush()

        course = Course(
            learning_path_id=lp.id, tenant_id=tenant.id, title="Journey Course",
            description="Test", order=1, estimated_hours=5, is_published=True
        )
        session.add(course)
        await session.flush()

        course_enrollment = CourseEnrollment(
            tenant_id=tenant.id, user_id=user.id, course_id=course.id
        )
        session.add(course_enrollment)
        await session.flush()

        module = Module(
            course_id=course.id, tenant_id=tenant.id, title="Journey Module",
            description="Test", order=1
        )
        session.add(module)
        await session.flush()

        lesson = Lesson(
            module_id=module.id, tenant_id=tenant.id, title="Journey Lesson",
            content="Content", content_type="text", order=1, estimated_minutes=10
        )
        session.add(lesson)
        await session.flush()

        assignment = Assignment(
            tenant_id=tenant.id, lesson_id=lesson.id, title="Journey Assignment",
            description="Test", instructions="Do it", max_score=100,
            is_published=True, created_by=user.id
        )
        session.add(assignment)
        await session.flush()

        assessment = Assessment(
            tenant_id=tenant.id, lesson_id=lesson.id, title="Journey Assessment",
            description="Test", passing_score=70, total_questions=10,
            is_published=True
        )
        session.add(assessment)
        await session.flush()

        user_assignment = UserAssignment(
            tenant_id=tenant.id, user_id=user.id, assignment_id=assignment.id,
            status="submitted", is_submitted=True, submitted_at=datetime.utcnow()
        )
        session.add(user_assignment)
        await session.flush()

        submission = AssignmentSubmission(
            user_assignment_id=user_assignment.id, tenant_id=tenant.id,
            submission_text="My work", submitted_at=datetime.utcnow()
        )
        session.add(submission)

        user_assessment = UserAssessment(
            tenant_id=tenant.id, user_id=user.id, assessment_id=assessment.id,
            score=90, max_score=100, percentage=90.0, is_passed=True,
            started_at=datetime.utcnow(), completed_at=datetime.utcnow()
        )
        session.add(user_assessment)

        lesson_progress = LessonProgress(
            tenant_id=tenant.id, user_id=user.id, lesson_id=lesson.id,
            course_id=course.id, is_completed=True, completed_at=datetime.utcnow()
        )
        session.add(lesson_progress)
        await session.commit()

        assignment_service = AssignmentService(session)
        assignment_history = await assignment_service.get_user_submission_history(user)
        assert len(assignment_history) >= 1, "Should have assignment history"

        assessment_service = AssessmentService(session)
        assessment_history = await assessment_service.get_user_assessment_history(user)
        assert len(assessment_history) >= 1, "Should have assessment history"

        progress_service = ProgressService(session)
        overall_progress = await progress_service.get_overall_progress(user)
        assert overall_progress["total_lessons_completed"] >= 1, "Should have completed lessons"

    await engine.dispose()
