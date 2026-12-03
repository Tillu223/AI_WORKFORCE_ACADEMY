"""Enrollment repository for database operations.

Phase 7.9.1: User Enrollment Management
"""

from typing import Optional
from datetime import datetime
from sqlalchemy import select, and_
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.enrollment import CourseEnrollment, LearningPathEnrollment, EnrollmentStatus
from app.models.learning import Course, LearningPath


class EnrollmentRepository:
    """Repository for enrollment database operations."""

    def __init__(self, session: AsyncSession):
        self.session = session

    # =========================================================================
    # Course Enrollment Operations
    # =========================================================================

    async def get_course_enrollment(
        self, user_id: int, course_id: int
    ) -> Optional[CourseEnrollment]:
        """Get a user's enrollment in a course."""
        result = await self.session.execute(
            select(CourseEnrollment).where(
                and_(
                    CourseEnrollment.user_id == user_id,
                    CourseEnrollment.course_id == course_id,
                )
            )
        )
        return result.scalar_one_or_none()

    async def get_course_enrollment_by_id(
        self, enrollment_id: int
    ) -> Optional[CourseEnrollment]:
        """Get course enrollment by ID."""
        result = await self.session.execute(
            select(CourseEnrollment).where(CourseEnrollment.id == enrollment_id)
        )
        return result.scalar_one_or_none()

    async def create_course_enrollment(
        self, tenant_id: int, user_id: int, course_id: int
    ) -> CourseEnrollment:
        """Create a new course enrollment."""
        enrollment = CourseEnrollment(
            tenant_id=tenant_id,
            user_id=user_id,
            course_id=course_id,
            status=EnrollmentStatus.ENROLLED,
            enrolled_at=datetime.utcnow(),
        )
        self.session.add(enrollment)
        await self.session.commit()
        await self.session.refresh(enrollment)
        return enrollment

    async def delete_course_enrollment(self, enrollment: CourseEnrollment) -> bool:
        """Delete a course enrollment."""
        await self.session.delete(enrollment)
        await self.session.commit()
        return True

    async def update_course_enrollment_status(
        self, enrollment: CourseEnrollment, status: EnrollmentStatus
    ) -> CourseEnrollment:
        """Update course enrollment status."""
        enrollment.status = status
        if status == EnrollmentStatus.COMPLETED:
            enrollment.completed_at = datetime.utcnow()
        await self.session.commit()
        await self.session.refresh(enrollment)
        return enrollment

    async def get_user_course_enrollments(
        self, user_id: int, tenant_id: int
    ) -> list[CourseEnrollment]:
        """Get all course enrollments for a user within their tenant."""
        result = await self.session.execute(
            select(CourseEnrollment)
            .options(selectinload(CourseEnrollment.course).selectinload(Course.learning_path))
            .where(
                and_(
                    CourseEnrollment.user_id == user_id,
                    CourseEnrollment.tenant_id == tenant_id,
                )
            )
            .order_by(CourseEnrollment.enrolled_at.desc())
        )
        return list(result.scalars().all())

    # =========================================================================
    # Learning Path Enrollment Operations
    # =========================================================================

    async def get_learning_path_enrollment(
        self, user_id: int, learning_path_id: int
    ) -> Optional[LearningPathEnrollment]:
        """Get a user's enrollment in a learning path."""
        result = await self.session.execute(
            select(LearningPathEnrollment).where(
                and_(
                    LearningPathEnrollment.user_id == user_id,
                    LearningPathEnrollment.learning_path_id == learning_path_id,
                )
            )
        )
        return result.scalar_one_or_none()

    async def get_learning_path_enrollment_by_id(
        self, enrollment_id: int
    ) -> Optional[LearningPathEnrollment]:
        """Get learning path enrollment by ID."""
        result = await self.session.execute(
            select(LearningPathEnrollment).where(LearningPathEnrollment.id == enrollment_id)
        )
        return result.scalar_one_or_none()

    async def create_learning_path_enrollment(
        self, tenant_id: int, user_id: int, learning_path_id: int
    ) -> LearningPathEnrollment:
        """Create a new learning path enrollment."""
        enrollment = LearningPathEnrollment(
            tenant_id=tenant_id,
            user_id=user_id,
            learning_path_id=learning_path_id,
            status=EnrollmentStatus.ENROLLED,
            enrolled_at=datetime.utcnow(),
        )
        self.session.add(enrollment)
        await self.session.commit()
        await self.session.refresh(enrollment)
        return enrollment

    async def delete_learning_path_enrollment(
        self, enrollment: LearningPathEnrollment
    ) -> bool:
        """Delete a learning path enrollment."""
        await self.session.delete(enrollment)
        await self.session.commit()
        return True

    async def update_learning_path_enrollment_status(
        self, enrollment: LearningPathEnrollment, status: EnrollmentStatus
    ) -> LearningPathEnrollment:
        """Update learning path enrollment status."""
        enrollment.status = status
        if status == EnrollmentStatus.COMPLETED:
            enrollment.completed_at = datetime.utcnow()
        await self.session.commit()
        await self.session.refresh(enrollment)
        return enrollment

    async def get_user_learning_path_enrollments(
        self, user_id: int, tenant_id: int
    ) -> list[LearningPathEnrollment]:
        """Get all learning path enrollments for a user within their tenant."""
        result = await self.session.execute(
            select(LearningPathEnrollment)
            .options(selectinload(LearningPathEnrollment.learning_path).selectinload(LearningPath.courses))
            .where(
                and_(
                    LearningPathEnrollment.user_id == user_id,
                    LearningPathEnrollment.tenant_id == tenant_id,
                )
            )
            .order_by(LearningPathEnrollment.enrolled_at.desc())
        )
        return list(result.scalars().all())

    # =========================================================================
    # Course lookup (for validation)
    # =========================================================================

    async def get_course(self, course_id: int) -> Optional[Course]:
        """Get a course by ID."""
        result = await self.session.execute(
            select(Course).where(Course.id == course_id)
        )
        return result.scalar_one_or_none()

    async def get_learning_path(self, learning_path_id: int) -> Optional[LearningPath]:
        """Get a learning path by ID."""
        result = await self.session.execute(
            select(LearningPath)
            .options(selectinload(LearningPath.courses))
            .where(LearningPath.id == learning_path_id)
        )
        return result.scalar_one_or_none()
