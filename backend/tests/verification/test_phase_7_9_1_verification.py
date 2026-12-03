"""
Phase 7.9.1 Final Verification Tests

This module verifies the four critical areas:
1. Database table creation (simulating Alembic migration)
2. Database persistence across sessions
3. Tenant consistency and isolation
4. Concurrent duplicate enrollment handling
"""

import pytest
import asyncio
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy import select, text
from sqlalchemy.exc import IntegrityError

from app.database import Base
from app.models.organization import Organization, Tenant
from app.models.user import User, Role
from app.models.learning import LearningPath, Course
from app.models.enrollment import CourseEnrollment, LearningPathEnrollment, EnrollmentStatus
from app.services.enrollment import EnrollmentService


# ============================================================================
# 1. DATABASE TABLE CREATION VERIFICATION
# ============================================================================

@pytest.mark.asyncio
async def test_enrollment_tables_created():
    """Verify enrollment tables are created with correct schema."""
    engine = create_async_engine("sqlite+aiosqlite:///:memory:")

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

        # Check course_enrollment table exists
        result = await conn.execute(text(
            "SELECT name FROM sqlite_master WHERE type='table' AND name='course_enrollment'"
        ))
        assert result.fetchone() is not None, "course_enrollment table not created"

        # Check learning_path_enrollment table exists
        result = await conn.execute(text(
            "SELECT name FROM sqlite_master WHERE type='table' AND name='learning_path_enrollment'"
        ))
        assert result.fetchone() is not None, "learning_path_enrollment table not created"

        # Verify course_enrollment columns
        result = await conn.execute(text("PRAGMA table_info(course_enrollment)"))
        columns = {row[1] for row in result.fetchall()}
        required_cols = {'id', 'tenant_id', 'user_id', 'course_id', 'status', 'enrolled_at'}
        assert required_cols.issubset(columns), f"Missing columns: {required_cols - columns}"

        # Verify learning_path_enrollment columns
        result = await conn.execute(text("PRAGMA table_info(learning_path_enrollment)"))
        columns = {row[1] for row in result.fetchall()}
        required_cols = {'id', 'tenant_id', 'user_id', 'learning_path_id', 'status', 'enrolled_at'}
        assert required_cols.issubset(columns), f"Missing columns: {required_cols - columns}"

    await engine.dispose()


@pytest.mark.asyncio
async def test_enrollment_unique_constraints():
    """Verify unique constraints on (user_id, course_id) and (user_id, learning_path_id)."""
    engine = create_async_engine("sqlite+aiosqlite:///:memory:")

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

        # Check course_enrollment unique index
        result = await conn.execute(text("PRAGMA index_list(course_enrollment)"))
        indexes = result.fetchall()
        has_unique = any(idx[2] == 1 for idx in indexes)
        assert has_unique, "course_enrollment missing unique constraint"

        # Check learning_path_enrollment unique index
        result = await conn.execute(text("PRAGMA index_list(learning_path_enrollment)"))
        indexes = result.fetchall()
        has_unique = any(idx[2] == 1 for idx in indexes)
        assert has_unique, "learning_path_enrollment missing unique constraint"

    await engine.dispose()


# ============================================================================
# 2. DATABASE PERSISTENCE VERIFICATION
# ============================================================================

@pytest.mark.asyncio
async def test_course_enrollment_persistence_across_sessions():
    """Verify course enrollment persists after session close and can be retrieved in new session."""
    engine = create_async_engine("sqlite+aiosqlite:///:memory:")

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    session_factory = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

    # Session 1: Create test data and enrollment
    async with session_factory() as session1:
        org = Organization(name="Persist Test Org", is_active=True)
        session1.add(org)
        await session1.flush()

        tenant = Tenant(organization_id=org.id, name="Persist Tenant", slug="persist", is_active=True)
        session1.add(tenant)
        await session1.flush()

        user = User(
            tenant_id=tenant.id, email="persist@test.com", username="persistuser",
            full_name="Persist User", password_hash="hash", is_active=True
        )
        session1.add(user)
        await session1.flush()

        lp = LearningPath(
            tenant_id=tenant.id, title="Persist LP", description="Test",
            difficulty_level="beginner", estimated_hours=10, is_published=True
        )
        session1.add(lp)
        await session1.flush()

        course = Course(
            learning_path_id=lp.id, tenant_id=tenant.id, title="Persist Course",
            description="Test", order=1, estimated_hours=5, is_published=True
        )
        session1.add(course)
        await session1.flush()

        # Use service to enroll
        service = EnrollmentService(session1)
        enrollment_response = await service.enroll_in_course(user, course.id)
        saved_enrollment_id = enrollment_response.id
        saved_user_id = user.id
        saved_course_id = course.id

    # Session 1 is now closed

    # Session 2: Retrieve enrollment in fresh session
    async with session_factory() as session2:
        result = await session2.execute(
            select(CourseEnrollment).where(CourseEnrollment.id == saved_enrollment_id)
        )
        retrieved = result.scalar_one_or_none()

        assert retrieved is not None, "Enrollment not persisted"
        assert retrieved.user_id == saved_user_id, "User ID mismatch"
        assert retrieved.course_id == saved_course_id, "Course ID mismatch"
        assert retrieved.status == EnrollmentStatus.ENROLLED, "Status mismatch"

    await engine.dispose()


@pytest.mark.asyncio
async def test_learning_path_enrollment_persistence_across_sessions():
    """Verify learning path enrollment persists after session close."""
    engine = create_async_engine("sqlite+aiosqlite:///:memory:")

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    session_factory = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

    # Session 1: Create data and enrollment
    async with session_factory() as session1:
        org = Organization(name="LP Persist Org", is_active=True)
        session1.add(org)
        await session1.flush()

        tenant = Tenant(organization_id=org.id, name="LP Tenant", slug="lp-persist", is_active=True)
        session1.add(tenant)
        await session1.flush()

        user = User(
            tenant_id=tenant.id, email="lp-persist@test.com", username="lppersist",
            full_name="LP Persist User", password_hash="hash", is_active=True
        )
        session1.add(user)
        await session1.flush()

        lp = LearningPath(
            tenant_id=tenant.id, title="Persist Test LP", description="Test",
            difficulty_level="intermediate", estimated_hours=20, is_published=True
        )
        session1.add(lp)
        await session1.flush()

        # Use service
        service = EnrollmentService(session1)
        enrollment_response = await service.enroll_in_learning_path(user, lp.id)
        saved_id = enrollment_response.id
        saved_lp_id = lp.id

    # Session 2: Fresh retrieval
    async with session_factory() as session2:
        result = await session2.execute(
            select(LearningPathEnrollment).where(LearningPathEnrollment.id == saved_id)
        )
        retrieved = result.scalar_one_or_none()

        assert retrieved is not None, "LP Enrollment not persisted"
        assert retrieved.learning_path_id == saved_lp_id, "Learning path ID mismatch"
        assert retrieved.status == EnrollmentStatus.ENROLLED, "Status mismatch"

    await engine.dispose()


# ============================================================================
# 3. TENANT CONSISTENCY VERIFICATION
# ============================================================================

@pytest.mark.asyncio
async def test_tenant_consistency_user_course_enrollment(test_session: AsyncSession):
    """Verify user, course, and enrollment all belong to the same tenant."""
    service = EnrollmentService(test_session)

    # Get existing tenant
    result = await test_session.execute(select(Tenant).limit(1))
    tenant = result.scalar_one()

    # Create user in this tenant
    user = User(
        tenant_id=tenant.id, email="tenant-consist@test.com", username="tenantconsist",
        full_name="Tenant Consist User", password_hash="hash", is_active=True
    )
    test_session.add(user)
    await test_session.flush()

    # Create learning path and course in same tenant
    lp = LearningPath(
        tenant_id=tenant.id, title="Tenant Consist LP", description="Test",
        difficulty_level="beginner", estimated_hours=10, is_published=True
    )
    test_session.add(lp)
    await test_session.flush()

    course = Course(
        learning_path_id=lp.id, tenant_id=tenant.id, title="Tenant Consist Course",
        description="Test", order=1, estimated_hours=5, is_published=True
    )
    test_session.add(course)
    await test_session.flush()

    # Enroll - should succeed
    enrollment_response = await service.enroll_in_course(user, course.id)

    # Verify all three have same tenant
    assert enrollment_response.tenant_id == tenant.id, "Enrollment tenant mismatch"
    assert user.tenant_id == tenant.id, "User tenant mismatch"

    # Verify course belongs to same tenant
    result = await test_session.execute(select(Course).where(Course.id == course.id))
    course_obj = result.scalar_one()
    assert course_obj.tenant_id == tenant.id, "Course tenant mismatch"


@pytest.mark.asyncio
async def test_cross_tenant_enrollment_rejected(test_session: AsyncSession):
    """Verify enrollment is rejected when user and course are in different tenants."""
    service = EnrollmentService(test_session)

    # Get existing org
    result = await test_session.execute(select(Organization).limit(1))
    org = result.scalar_one()

    # Create second tenant
    tenant2 = Tenant(organization_id=org.id, name="Other Tenant", slug="other", is_active=True)
    test_session.add(tenant2)
    await test_session.flush()

    # Get first tenant
    result = await test_session.execute(select(Tenant).where(Tenant.slug == "test-tenant"))
    tenant1 = result.scalar_one()

    # Create user in tenant1
    user = User(
        tenant_id=tenant1.id, email="cross-tenant@test.com", username="crosstenant",
        full_name="Cross Tenant User", password_hash="hash", is_active=True
    )
    test_session.add(user)
    await test_session.flush()

    # Create learning path and course in tenant2
    lp = LearningPath(
        tenant_id=tenant2.id, title="Other Tenant LP", description="Test",
        difficulty_level="beginner", estimated_hours=10, is_published=True
    )
    test_session.add(lp)
    await test_session.flush()

    course = Course(
        learning_path_id=lp.id, tenant_id=tenant2.id, title="Other Tenant Course",
        description="Test", order=1, estimated_hours=5, is_published=True
    )
    test_session.add(course)
    await test_session.flush()

    # Try to enroll - should be rejected with PermissionError
    with pytest.raises(PermissionError) as exc_info:
        await service.enroll_in_course(user, course.id)

    assert "tenant" in str(exc_info.value).lower(), "Should mention tenant in error"


@pytest.mark.asyncio
async def test_tenant_id_from_user_not_overridable(test_session: AsyncSession):
    """Verify tenant_id is always derived from user, not from any input."""
    service = EnrollmentService(test_session)

    # Get tenant
    result = await test_session.execute(select(Tenant).limit(1))
    tenant = result.scalar_one()

    # Create user
    user = User(
        tenant_id=tenant.id, email="override-test@test.com", username="overridetest",
        full_name="Override Test User", password_hash="hash", is_active=True
    )
    test_session.add(user)
    await test_session.flush()

    # Create LP and course
    lp = LearningPath(
        tenant_id=tenant.id, title="Override Test LP", description="Test",
        difficulty_level="beginner", estimated_hours=10, is_published=True
    )
    test_session.add(lp)
    await test_session.flush()

    course = Course(
        learning_path_id=lp.id, tenant_id=tenant.id, title="Override Test Course",
        description="Test", order=1, estimated_hours=5, is_published=True
    )
    test_session.add(course)
    await test_session.flush()

    # The service method signature only accepts User object
    # It extracts tenant_id from user.tenant_id internally
    enrollment_response = await service.enroll_in_course(user, course.id)

    assert enrollment_response.tenant_id == user.tenant_id, "tenant_id must come from user"


# ============================================================================
# 4. CONCURRENT DUPLICATE ENROLLMENT VERIFICATION
# ============================================================================

@pytest.mark.asyncio
async def test_concurrent_course_enrollment_only_one_created():
    """Test two simultaneous enrollment requests create only one record."""
    engine = create_async_engine("sqlite+aiosqlite:///:memory:")

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    session_factory = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

    # Setup: Create test data
    async with session_factory() as setup_session:
        org = Organization(name="Concurrent Org", is_active=True)
        setup_session.add(org)
        await setup_session.flush()

        tenant = Tenant(organization_id=org.id, name="Concurrent Tenant", slug="concurrent", is_active=True)
        setup_session.add(tenant)
        await setup_session.flush()

        user = User(
            tenant_id=tenant.id, email="concurrent@test.com", username="concurrent",
            full_name="Concurrent User", password_hash="hash", is_active=True
        )
        setup_session.add(user)
        await setup_session.flush()

        lp = LearningPath(
            tenant_id=tenant.id, title="Concurrent LP", description="Test",
            difficulty_level="beginner", estimated_hours=10, is_published=True
        )
        setup_session.add(lp)
        await setup_session.flush()

        course = Course(
            learning_path_id=lp.id, tenant_id=tenant.id, title="Concurrent Course",
            description="Test", order=1, estimated_hours=5, is_published=True
        )
        setup_session.add(course)
        await setup_session.commit()

        user_id = user.id
        course_id = course.id
        tenant_id = tenant.id

    # Simulate concurrent enrollment attempts
    results = []
    errors = []

    async def enroll_attempt(attempt_num: int):
        async with session_factory() as session:
            try:
                # Re-fetch user for this session
                result = await session.execute(select(User).where(User.id == user_id))
                user = result.scalar_one()

                service = EnrollmentService(session)
                enrollment = await service.enroll_in_course(user, course_id)
                results.append((attempt_num, enrollment))
            except (IntegrityError, ValueError) as e:
                errors.append((attempt_num, str(e)))
            except Exception as e:
                errors.append((attempt_num, f"{type(e).__name__}: {e}"))

    # Run two concurrent enrollment attempts
    await asyncio.gather(
        enroll_attempt(1),
        enroll_attempt(2),
    )

    # Verify: Only one enrollment should exist
    async with session_factory() as verify_session:
        result = await verify_session.execute(
            select(CourseEnrollment).where(
                CourseEnrollment.user_id == user_id,
                CourseEnrollment.course_id == course_id
            )
        )
        enrollments = result.scalars().all()

        assert len(enrollments) == 1, f"Expected 1 enrollment, found {len(enrollments)}. Errors: {errors}"

    # At least one attempt should succeed
    successful = [r for r in results if r[1] is not None]
    assert len(successful) >= 1, f"At least one enrollment should succeed. Results: {results}, Errors: {errors}"

    await engine.dispose()


@pytest.mark.asyncio
async def test_concurrent_learning_path_enrollment_only_one_created():
    """Test two simultaneous LP enrollment requests create only one record."""
    engine = create_async_engine("sqlite+aiosqlite:///:memory:")

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    session_factory = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

    # Setup
    async with session_factory() as setup_session:
        org = Organization(name="LP Concurrent Org", is_active=True)
        setup_session.add(org)
        await setup_session.flush()

        tenant = Tenant(organization_id=org.id, name="LP Concurrent", slug="lp-concurrent", is_active=True)
        setup_session.add(tenant)
        await setup_session.flush()

        user = User(
            tenant_id=tenant.id, email="lp-concurrent@test.com", username="lpconcurrent",
            full_name="LP Concurrent User", password_hash="hash", is_active=True
        )
        setup_session.add(user)
        await setup_session.flush()

        lp = LearningPath(
            tenant_id=tenant.id, title="LP Concurrent Test", description="Test",
            difficulty_level="advanced", estimated_hours=30, is_published=True
        )
        setup_session.add(lp)
        await setup_session.commit()

        user_id = user.id
        lp_id = lp.id

    results = []
    errors = []

    async def enroll_attempt(attempt_num: int):
        async with session_factory() as session:
            try:
                result = await session.execute(select(User).where(User.id == user_id))
                user = result.scalar_one()

                service = EnrollmentService(session)
                enrollment = await service.enroll_in_learning_path(user, lp_id)
                results.append((attempt_num, enrollment))
            except (IntegrityError, ValueError) as e:
                errors.append((attempt_num, str(e)))
            except Exception as e:
                errors.append((attempt_num, f"{type(e).__name__}: {e}"))

    await asyncio.gather(
        enroll_attempt(1),
        enroll_attempt(2),
    )

    # Verify only one enrollment
    async with session_factory() as verify_session:
        result = await verify_session.execute(
            select(LearningPathEnrollment).where(
                LearningPathEnrollment.user_id == user_id,
                LearningPathEnrollment.learning_path_id == lp_id
            )
        )
        enrollments = result.scalars().all()

        assert len(enrollments) == 1, f"Expected 1 LP enrollment, found {len(enrollments)}. Errors: {errors}"

    successful = [r for r in results if r[1] is not None]
    assert len(successful) >= 1, f"At least one LP enrollment should succeed. Results: {results}, Errors: {errors}"

    await engine.dispose()


@pytest.mark.asyncio
async def test_duplicate_enrollment_handled_gracefully(test_session: AsyncSession):
    """Verify duplicate enrollment raises ValueError instead of crashing."""
    service = EnrollmentService(test_session)

    # Get tenant
    result = await test_session.execute(select(Tenant).limit(1))
    tenant = result.scalar_one()

    # Create user
    user = User(
        tenant_id=tenant.id, email="duplicate-grace@test.com", username="dupgrace",
        full_name="Duplicate Grace User", password_hash="hash", is_active=True
    )
    test_session.add(user)
    await test_session.flush()

    # Create LP and course
    lp = LearningPath(
        tenant_id=tenant.id, title="Duplicate Grace LP", description="Test",
        difficulty_level="beginner", estimated_hours=10, is_published=True
    )
    test_session.add(lp)
    await test_session.flush()

    course = Course(
        learning_path_id=lp.id, tenant_id=tenant.id, title="Duplicate Grace Course",
        description="Test", order=1, estimated_hours=5, is_published=True
    )
    test_session.add(course)
    await test_session.flush()

    # First enrollment - should succeed
    enrollment1 = await service.enroll_in_course(user, course.id)
    assert enrollment1 is not None, "First enrollment should succeed"

    # Second enrollment attempt - should raise ValueError gracefully
    with pytest.raises(ValueError) as exc_info:
        await service.enroll_in_course(user, course.id)

    assert "already enrolled" in str(exc_info.value).lower(), "Should indicate already enrolled"
