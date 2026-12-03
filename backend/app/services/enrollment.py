"""Enrollment service for business logic.

Phase 7.9.1: User Enrollment Management
Security: All operations derive user identity from the authenticated user object.
"""

from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.enrollment import CourseEnrollment, LearningPathEnrollment, EnrollmentStatus
from app.models.user import User
from app.repositories.enrollment import EnrollmentRepository
from app.schemas.enrollment import (
    CourseEnrollmentResponse,
    CourseEnrollmentWithDetails,
    LearningPathEnrollmentResponse,
    LearningPathEnrollmentWithDetails,
    MyEnrollmentsResponse,
)


class EnrollmentService:
    """Service for enrollment operations.

    Security: All methods receive the authenticated User object.
    User identity is NEVER accepted from client input.
    """

    def __init__(self, session: AsyncSession):
        self.session = session
        self.repository = EnrollmentRepository(session)

    # =========================================================================
    # Course Enrollment Operations
    # =========================================================================

    async def enroll_in_course(
        self, user: User, course_id: int
    ) -> CourseEnrollmentResponse:
        """Enroll the authenticated user in a course.

        Args:
            user: Authenticated user from JWT token
            course_id: Course to enroll in

        Returns:
            CourseEnrollmentResponse

        Raises:
            ValueError: If course not found, tenant mismatch, or already enrolled
        """
        # Validate course exists
        course = await self.repository.get_course(course_id)
        if not course:
            raise ValueError("Course not found")

        # Tenant isolation: user can only enroll in courses within their tenant
        if course.tenant_id != user.tenant_id:
            raise PermissionError("Access denied: course not in your tenant")

        # Check if already enrolled
        existing = await self.repository.get_course_enrollment(user.id, course_id)
        if existing:
            raise ValueError("Already enrolled in this course")

        # Create enrollment
        enrollment = await self.repository.create_course_enrollment(
            tenant_id=user.tenant_id,
            user_id=user.id,
            course_id=course_id,
        )
        return CourseEnrollmentResponse.model_validate(enrollment)

    async def unenroll_from_course(self, user: User, course_id: int) -> bool:
        """Unenroll the authenticated user from a course.

        Args:
            user: Authenticated user from JWT token
            course_id: Course to unenroll from

        Returns:
            True if unenrolled successfully

        Raises:
            ValueError: If not enrolled
        """
        enrollment = await self.repository.get_course_enrollment(user.id, course_id)
        if not enrollment:
            raise ValueError("Not enrolled in this course")

        # Verify tenant (defense in depth)
        if enrollment.tenant_id != user.tenant_id:
            raise PermissionError("Access denied")

        return await self.repository.delete_course_enrollment(enrollment)

    async def get_course_enrollment(
        self, user: User, course_id: int
    ) -> Optional[CourseEnrollmentResponse]:
        """Get the authenticated user's enrollment in a course.

        Args:
            user: Authenticated user from JWT token
            course_id: Course ID

        Returns:
            CourseEnrollmentResponse or None
        """
        enrollment = await self.repository.get_course_enrollment(user.id, course_id)
        if enrollment and enrollment.tenant_id == user.tenant_id:
            return CourseEnrollmentResponse.model_validate(enrollment)
        return None

    async def check_course_enrollment(self, user: User, course_id: int) -> bool:
        """Check if the authenticated user is enrolled in a course.

        Args:
            user: Authenticated user from JWT token
            course_id: Course ID

        Returns:
            True if enrolled
        """
        enrollment = await self.repository.get_course_enrollment(user.id, course_id)
        return enrollment is not None and enrollment.tenant_id == user.tenant_id

    # =========================================================================
    # Learning Path Enrollment Operations
    # =========================================================================

    async def enroll_in_learning_path(
        self, user: User, learning_path_id: int
    ) -> LearningPathEnrollmentResponse:
        """Enroll the authenticated user in a learning path.

        Args:
            user: Authenticated user from JWT token
            learning_path_id: Learning path to enroll in

        Returns:
            LearningPathEnrollmentResponse

        Raises:
            ValueError: If learning path not found or already enrolled
            PermissionError: If tenant mismatch
        """
        # Validate learning path exists
        learning_path = await self.repository.get_learning_path(learning_path_id)
        if not learning_path:
            raise ValueError("Learning path not found")

        # Tenant isolation
        if learning_path.tenant_id != user.tenant_id:
            raise PermissionError("Access denied: learning path not in your tenant")

        # Check if already enrolled
        existing = await self.repository.get_learning_path_enrollment(
            user.id, learning_path_id
        )
        if existing:
            raise ValueError("Already enrolled in this learning path")

        # Create enrollment
        enrollment = await self.repository.create_learning_path_enrollment(
            tenant_id=user.tenant_id,
            user_id=user.id,
            learning_path_id=learning_path_id,
        )
        return LearningPathEnrollmentResponse.model_validate(enrollment)

    async def unenroll_from_learning_path(
        self, user: User, learning_path_id: int
    ) -> bool:
        """Unenroll the authenticated user from a learning path.

        Args:
            user: Authenticated user from JWT token
            learning_path_id: Learning path to unenroll from

        Returns:
            True if unenrolled successfully

        Raises:
            ValueError: If not enrolled
        """
        enrollment = await self.repository.get_learning_path_enrollment(
            user.id, learning_path_id
        )
        if not enrollment:
            raise ValueError("Not enrolled in this learning path")

        # Verify tenant (defense in depth)
        if enrollment.tenant_id != user.tenant_id:
            raise PermissionError("Access denied")

        return await self.repository.delete_learning_path_enrollment(enrollment)

    async def get_learning_path_enrollment(
        self, user: User, learning_path_id: int
    ) -> Optional[LearningPathEnrollmentResponse]:
        """Get the authenticated user's enrollment in a learning path.

        Args:
            user: Authenticated user from JWT token
            learning_path_id: Learning path ID

        Returns:
            LearningPathEnrollmentResponse or None
        """
        enrollment = await self.repository.get_learning_path_enrollment(
            user.id, learning_path_id
        )
        if enrollment and enrollment.tenant_id == user.tenant_id:
            return LearningPathEnrollmentResponse.model_validate(enrollment)
        return None

    async def check_learning_path_enrollment(
        self, user: User, learning_path_id: int
    ) -> bool:
        """Check if the authenticated user is enrolled in a learning path.

        Args:
            user: Authenticated user from JWT token
            learning_path_id: Learning path ID

        Returns:
            True if enrolled
        """
        enrollment = await self.repository.get_learning_path_enrollment(
            user.id, learning_path_id
        )
        return enrollment is not None and enrollment.tenant_id == user.tenant_id

    # =========================================================================
    # Get All User Enrollments
    # =========================================================================

    async def get_my_enrollments(self, user: User) -> MyEnrollmentsResponse:
        """Get all enrollments for the authenticated user.

        Args:
            user: Authenticated user from JWT token

        Returns:
            MyEnrollmentsResponse with learning paths and courses
        """
        # Get learning path enrollments with details
        lp_enrollments = await self.repository.get_user_learning_path_enrollments(
            user.id, user.tenant_id
        )
        learning_paths = []
        for enrollment in lp_enrollments:
            lp = enrollment.learning_path
            course_count = len(lp.courses) if lp.courses else 0
            learning_paths.append(
                LearningPathEnrollmentWithDetails(
                    id=enrollment.id,
                    tenant_id=enrollment.tenant_id,
                    user_id=enrollment.user_id,
                    learning_path_id=enrollment.learning_path_id,
                    status=enrollment.status,
                    enrolled_at=enrollment.enrolled_at,
                    completed_at=enrollment.completed_at,
                    created_at=enrollment.created_at,
                    updated_at=enrollment.updated_at,
                    learning_path_title=lp.title,
                    learning_path_description=lp.description,
                    difficulty_level=lp.difficulty_level,
                    estimated_hours=lp.estimated_hours,
                    course_count=course_count,
                    courses_completed=0,  # Progress tracking is Phase 7.9.4
                    progress_percentage=0.0,  # Progress tracking is Phase 7.9.4
                )
            )

        # Get course enrollments with details
        course_enrollments = await self.repository.get_user_course_enrollments(
            user.id, user.tenant_id
        )
        courses = []
        for enrollment in course_enrollments:
            course = enrollment.course
            lp = course.learning_path
            courses.append(
                CourseEnrollmentWithDetails(
                    id=enrollment.id,
                    tenant_id=enrollment.tenant_id,
                    user_id=enrollment.user_id,
                    course_id=enrollment.course_id,
                    status=enrollment.status,
                    enrolled_at=enrollment.enrolled_at,
                    completed_at=enrollment.completed_at,
                    created_at=enrollment.created_at,
                    updated_at=enrollment.updated_at,
                    course_title=course.title,
                    course_description=course.description,
                    learning_path_id=lp.id,
                    learning_path_title=lp.title,
                )
            )

        return MyEnrollmentsResponse(
            learning_paths=learning_paths,
            courses=courses,
        )

    async def get_my_learning_path_enrollments(
        self, user: User
    ) -> list[LearningPathEnrollmentWithDetails]:
        """Get learning path enrollments for the authenticated user.

        Args:
            user: Authenticated user from JWT token

        Returns:
            List of learning path enrollments with details
        """
        response = await self.get_my_enrollments(user)
        return response.learning_paths

    async def get_my_course_enrollments(
        self, user: User
    ) -> list[CourseEnrollmentWithDetails]:
        """Get course enrollments for the authenticated user.

        Args:
            user: Authenticated user from JWT token

        Returns:
            List of course enrollments with details
        """
        response = await self.get_my_enrollments(user)
        return response.courses
