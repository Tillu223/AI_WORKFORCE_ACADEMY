"""Assignment repositories."""

from typing import Optional
from datetime import datetime
from sqlalchemy import select, func, and_, Integer
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload
from app.models.assignment import Assignment, UserAssignment, AssignmentSubmission
from app.repositories.base import BaseRepository


class AssignmentRepository(BaseRepository[Assignment]):
    """Repository for assignments."""

    def __init__(self, session: AsyncSession):
        """Initialize assignment repository."""
        super().__init__(session, Assignment)

    async def get_by_course(self, course_id: int, skip: int = 0, limit: int = 100):
        """Get assignments in a course."""
        result = await self.session.execute(
            select(self.model)
            .where(self.model.lesson_id.isnot(None))
            .offset(skip)
            .limit(limit)
        )
        return result.scalars().all()

    async def get_published(self, tenant_id: int, skip: int = 0, limit: int = 100):
        """Get published assignments."""
        result = await self.session.execute(
            select(self.model)
            .where(self.model.tenant_id == tenant_id)
            .where(self.model.is_published == True)
            .offset(skip)
            .limit(limit)
        )
        return result.scalars().all()

    async def get_with_submissions(self, assignment_id: int):
        """Get assignment with all submissions."""
        result = await self.session.execute(
            select(self.model)
            .where(self.model.id == assignment_id)
            .options(joinedload(self.model.submissions))
        )
        return result.scalars().unique().first()

    async def get_by_tenant(self, tenant_id: int, skip: int = 0, limit: int = 100):
        """Get assignments for a tenant."""
        result = await self.session.execute(
            select(self.model)
            .where(self.model.tenant_id == tenant_id)
            .offset(skip)
            .limit(limit)
        )
        return result.scalars().all()


class UserAssignmentRepository(BaseRepository[UserAssignment]):
    """Repository for user assignments."""

    def __init__(self, session: AsyncSession):
        """Initialize user assignment repository."""
        super().__init__(session, UserAssignment)

    async def get_by_user_assignment(
        self, user_id: int, assignment_id: int
    ) -> Optional[UserAssignment]:
        """Get user's assignment record."""
        result = await self.session.execute(
            select(self.model).where(
                (self.model.user_id == user_id)
                & (self.model.assignment_id == assignment_id)
            )
        )
        return result.scalars().first()

    async def get_user_assignments(
        self, user_id: int, tenant_id: int, skip: int = 0, limit: int = 100
    ):
        """Get all assignments for a user."""
        result = await self.session.execute(
            select(self.model)
            .where(self.model.user_id == user_id)
            .where(self.model.tenant_id == tenant_id)
            .offset(skip)
            .limit(limit)
        )
        return result.scalars().all()

    async def get_pending(
        self, user_id: int, tenant_id: int, skip: int = 0, limit: int = 100
    ):
        """Get pending assignments for a user."""
        result = await self.session.execute(
            select(self.model)
            .where(self.model.user_id == user_id)
            .where(self.model.tenant_id == tenant_id)
            .where(self.model.status == "assigned")
            .offset(skip)
            .limit(limit)
        )
        return result.scalars().all()

    async def get_submitted(
        self, user_id: int, tenant_id: int, skip: int = 0, limit: int = 100
    ):
        """Get submitted assignments for a user."""
        result = await self.session.execute(
            select(self.model)
            .where(self.model.user_id == user_id)
            .where(self.model.tenant_id == tenant_id)
            .where(self.model.is_submitted == True)
            .offset(skip)
            .limit(limit)
        )
        return result.scalars().all()

    async def get_graded(
        self, user_id: int, tenant_id: int, skip: int = 0, limit: int = 100
    ):
        """Get graded assignments for a user."""
        result = await self.session.execute(
            select(self.model)
            .where(self.model.user_id == user_id)
            .where(self.model.tenant_id == tenant_id)
            .where(self.model.is_graded == True)
            .offset(skip)
            .limit(limit)
        )
        return result.scalars().all()

    async def get_assignment_submissions(
        self, assignment_id: int, tenant_id: int, skip: int = 0, limit: int = 100
    ):
        """Get all submissions for an assignment."""
        result = await self.session.execute(
            select(self.model)
            .where(self.model.assignment_id == assignment_id)
            .where(self.model.tenant_id == tenant_id)
            .offset(skip)
            .limit(limit)
        )
        return result.scalars().all()

    async def get_assignment_stats(self, assignment_id: int):
        """Get assignment statistics."""
        result = await self.session.execute(
            select(
                func.count(self.model.id).label("total"),
                func.sum(
                    (self.model.is_graded == True).cast(Integer)
                ).label("graded"),
                func.avg(self.model.score).label("avg_score"),
                func.max(self.model.score).label("max_score"),
                func.min(self.model.score).label("min_score"),
            ).where(self.model.assignment_id == assignment_id)
        )
        return result.first()


class AssignmentSubmissionRepository(BaseRepository[AssignmentSubmission]):
    """Repository for assignment submissions."""

    def __init__(self, session: AsyncSession):
        """Initialize submission repository."""
        super().__init__(session, AssignmentSubmission)

    async def get_by_user_assignment(
        self, user_assignment_id: int
    ) -> Optional[AssignmentSubmission]:
        """Get submission for a user assignment."""
        result = await self.session.execute(
            select(self.model).where(
                self.model.user_assignment_id == user_assignment_id
            )
        )
        return result.scalars().first()

    async def get_latest_submission(
        self, user_assignment_id: int
    ) -> Optional[AssignmentSubmission]:
        """Get latest submission for a user assignment."""
        result = await self.session.execute(
            select(self.model)
            .where(self.model.user_assignment_id == user_assignment_id)
            .order_by(self.model.submitted_at.desc())
            .limit(1)
        )
        return result.scalars().first()

    async def get_submission_history(
        self, user_assignment_id: int, skip: int = 0, limit: int = 100
    ):
        """Get submission history for a user assignment."""
        result = await self.session.execute(
            select(self.model)
            .where(self.model.user_assignment_id == user_assignment_id)
            .order_by(self.model.submitted_at.desc())
            .offset(skip)
            .limit(limit)
        )
        return result.scalars().all()
