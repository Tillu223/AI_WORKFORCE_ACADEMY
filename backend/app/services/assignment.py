"""Assignment services."""

from typing import Optional
from datetime import datetime, timedelta
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.assignment import Assignment, UserAssignment, AssignmentSubmission
from app.repositories.assignment import (
    AssignmentRepository,
    UserAssignmentRepository,
    AssignmentSubmissionRepository,
)
from app.schemas.assignment import (
    AssignmentCreate,
    AssignmentUpdate,
    UserAssignmentCreate,
    SubmissionCreate,
    SubmissionGradeRequest,
)


class AssignmentService:
    """Service for assignment operations."""

    def __init__(self, session: AsyncSession):
        """Initialize assignment service."""
        self.session = session
        self.assignment_repo = AssignmentRepository(session)
        self.user_assignment_repo = UserAssignmentRepository(session)
        self.submission_repo = AssignmentSubmissionRepository(session)

    async def create_assignment(
        self, tenant_id: int, created_by: int, data: AssignmentCreate
    ) -> Assignment:
        """Create new assignment."""
        create_dict = {
            **data.model_dump(),
            'tenant_id': tenant_id,
            'created_by': created_by,
            'is_published': False,
        }
        return await self.assignment_repo.create(create_dict)

    async def get_assignment(self, assignment_id: int) -> Optional[Assignment]:
        """Get assignment by ID."""
        return await self.assignment_repo.get(assignment_id)

    async def get_assignment_with_submissions(
        self, assignment_id: int
    ) -> Optional[Assignment]:
        """Get assignment with all submissions."""
        return await self.assignment_repo.get_with_submissions(assignment_id)

    async def get_tenant_assignments(
        self, tenant_id: int, skip: int = 0, limit: int = 100
    ):
        """Get all assignments for a tenant."""
        return await self.assignment_repo.get_by_tenant(tenant_id, skip, limit)

    async def get_published_assignments(
        self, tenant_id: int, skip: int = 0, limit: int = 100
    ):
        """Get published assignments for a tenant."""
        return await self.assignment_repo.get_published(tenant_id, skip, limit)

    async def update_assignment(
        self, assignment_id: int, data: AssignmentUpdate
    ) -> Optional[Assignment]:
        """Update assignment."""
        assignment = await self.assignment_repo.get(assignment_id)
        if not assignment:
            return None
        update_data = data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(assignment, field, value)
        assignment.updated_at = datetime.utcnow()
        return await self.assignment_repo.update(assignment)

    async def delete_assignment(self, assignment_id: int) -> bool:
        """Delete assignment."""
        return await self.assignment_repo.delete(assignment_id)

    async def publish_assignment(self, assignment_id: int) -> Optional[Assignment]:
        """Publish assignment."""
        assignment = await self.assignment_repo.get(assignment_id)
        if not assignment:
            return None
        assignment.is_published = True
        assignment.updated_at = datetime.utcnow()
        return await self.assignment_repo.update(assignment)

    async def assign_to_user(
        self, tenant_id: int, user_id: int, assignment_id: int
    ) -> Optional[UserAssignment]:
        """Assign assignment to user."""
        existing = await self.user_assignment_repo.get_by_user_assignment(
            user_id, assignment_id
        )
        if existing:
            return existing

        assign_dict = {
            'user_id': user_id,
            'assignment_id': assignment_id,
            'tenant_id': tenant_id,
            'status': 'assigned',
        }
        return await self.user_assignment_repo.create(assign_dict)

    async def get_user_assignment(
        self, user_id: int, assignment_id: int
    ) -> Optional[UserAssignment]:
        """Get user's assignment record."""
        return await self.user_assignment_repo.get_by_user_assignment(
            user_id, assignment_id
        )

    async def get_user_assignments(
        self, user_id: int, tenant_id: int, skip: int = 0, limit: int = 100
    ):
        """Get all assignments for a user."""
        return await self.user_assignment_repo.get_user_assignments(
            user_id, tenant_id, skip, limit
        )

    async def get_user_pending_assignments(
        self, user_id: int, tenant_id: int, skip: int = 0, limit: int = 100
    ):
        """Get pending assignments for a user."""
        return await self.user_assignment_repo.get_pending(
            user_id, tenant_id, skip, limit
        )

    async def submit_assignment(
        self, user_id: int, assignment_id: int, submission_data: SubmissionCreate
    ) -> Optional[UserAssignment]:
        """Submit assignment."""
        user_assignment = await self.user_assignment_repo.get_by_user_assignment(
            user_id, assignment_id
        )
        if not user_assignment:
            return None

        assignment = await self.assignment_repo.get(assignment_id)
        if not assignment:
            return None

        now = datetime.utcnow()
        is_late = (
            assignment.due_date
            and assignment.due_date < now
            and not assignment.allow_late_submission
        )
        if is_late:
            return None

        submission_dict = {
            'user_assignment_id': user_assignment.id,
            'tenant_id': user_assignment.tenant_id,
            'file_name': getattr(submission_data, "file_name", None),
            'file_type': getattr(submission_data, "file_type", None),
            'file_size': getattr(submission_data, "file_size", None),
            's3_key': getattr(submission_data, "s3_key", None),
            's3_url': getattr(submission_data, "s3_url", None),
            'submission_text': getattr(submission_data, "submission_text", None),
            'submitted_at': now,
        }
        await self.submission_repo.create(submission_dict)

        user_assignment.is_submitted = True
        user_assignment.submitted_at = now
        user_assignment.status = "submitted"
        return await self.user_assignment_repo.update(user_assignment)

    async def grade_submission(
        self,
        user_id: int,
        assignment_id: int,
        grader_id: int,
        grade_data: SubmissionGradeRequest,
    ) -> Optional[UserAssignment]:
        """Grade user's assignment submission."""
        user_assignment = await self.user_assignment_repo.get_by_user_assignment(
            user_id, assignment_id
        )
        if not user_assignment:
            return None

        assignment = await self.assignment_repo.get(assignment_id)
        if not assignment:
            return None

        late_penalty = 0
        if (
            user_assignment.submitted_at
            and assignment.due_date
            and user_assignment.submitted_at > assignment.due_date
            and assignment.late_penalty_percent > 0
        ):
            late_penalty = (
                grade_data.score * assignment.late_penalty_percent / 100
            )

        final_score = grade_data.score - late_penalty
        final_score = max(0, min(final_score, assignment.max_score))

        user_assignment.score = final_score
        user_assignment.max_score = assignment.max_score
        user_assignment.feedback = grade_data.feedback
        user_assignment.is_graded = True
        user_assignment.graded_by = grader_id
        user_assignment.graded_at = datetime.utcnow()
        user_assignment.status = "graded"

        return await self.user_assignment_repo.update(user_assignment)

    async def get_assignment_stats(self, assignment_id: int):
        """Get assignment statistics."""
        return await self.user_assignment_repo.get_assignment_stats(assignment_id)

    async def get_assignment_submissions(
        self, assignment_id: int, tenant_id: int, skip: int = 0, limit: int = 100
    ):
        """Get all submissions for an assignment."""
        return await self.user_assignment_repo.get_assignment_submissions(
            assignment_id, tenant_id, skip, limit
        )

    # Phase 7.9.2: Assignment Submission History
    async def get_user_submission_history(
        self, user, skip: int = 0, limit: int = 100
    ) -> list[dict]:
        """Get user's submission history for all assignments.

        Security: User identity comes from the authenticated User object.
        """
        from sqlalchemy import select
        from sqlalchemy.orm import joinedload

        user_assignments = await self.user_assignment_repo.get_user_assignments(
            user.id, user.tenant_id, skip, limit
        )

        results = []
        for ua in user_assignments:
            assignment = await self.assignment_repo.get(ua.assignment_id)
            submissions = await self.submission_repo.get_submission_history(ua.id)

            results.append({
                "assignment_id": ua.assignment_id,
                "assignment_title": assignment.title if assignment else "Unknown",
                "status": ua.status,
                "is_submitted": ua.is_submitted,
                "is_graded": ua.is_graded,
                "score": ua.score,
                "max_score": ua.max_score,
                "feedback": ua.feedback,
                "submitted_at": ua.submitted_at,
                "graded_at": ua.graded_at,
                "submission_count": len(submissions),
                "submissions": submissions,
            })

        return results

    async def get_user_assignment_submission(
        self, user, assignment_id: int
    ) -> Optional[dict]:
        """Get user's submission for a specific assignment.

        Security: User identity comes from the authenticated User object.
        """
        user_assignment = await self.user_assignment_repo.get_by_user_assignment(
            user.id, assignment_id
        )
        if not user_assignment:
            return None

        if user_assignment.tenant_id != user.tenant_id:
            raise PermissionError("Cannot access submission from another tenant")

        assignment = await self.assignment_repo.get(assignment_id)
        submissions = await self.submission_repo.get_submission_history(
            user_assignment.id
        )

        return {
            "assignment_id": assignment_id,
            "assignment_title": assignment.title if assignment else "Unknown",
            "status": user_assignment.status,
            "is_submitted": user_assignment.is_submitted,
            "is_graded": user_assignment.is_graded,
            "score": user_assignment.score,
            "max_score": user_assignment.max_score,
            "feedback": user_assignment.feedback,
            "submitted_at": user_assignment.submitted_at,
            "graded_at": user_assignment.graded_at,
            "submission_count": len(submissions),
            "submissions": submissions,
        }
