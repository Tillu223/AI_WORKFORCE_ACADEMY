"""Mentor-related repositories."""

from typing import List, Optional
from sqlalchemy import select, and_
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload

from app.repositories.base import BaseRepository
from app.models.mentor import MentorTrainee, MentorFeedback


class MentorTraineeRepository(BaseRepository[MentorTrainee]):
    """Repository for mentor-trainee assignments."""

    def __init__(self, session: AsyncSession):
        super().__init__(session, MentorTrainee)

    async def get_by_mentor_and_tenant(
        self, mentor_id: int, tenant_id: int, skip: int = 0, limit: int = 100, active_only: bool = True
    ) -> List[MentorTrainee]:
        """Get trainees assigned to a mentor within a tenant."""
        query = select(MentorTrainee).where(
            and_(
                MentorTrainee.mentor_id == mentor_id,
                MentorTrainee.tenant_id == tenant_id,
            )
        )
        if active_only:
            query = query.where(MentorTrainee.is_active == True)
        query = query.options(joinedload(MentorTrainee.trainee)).offset(skip).limit(limit)
        result = await self.session.execute(query)
        return result.scalars().unique().all()

    async def get_by_trainee_and_tenant(
        self, trainee_id: int, tenant_id: int, active_only: bool = True
    ) -> List[MentorTrainee]:
        """Get mentors assigned to a trainee within a tenant."""
        query = select(MentorTrainee).where(
            and_(
                MentorTrainee.trainee_id == trainee_id,
                MentorTrainee.tenant_id == tenant_id,
            )
        )
        if active_only:
            query = query.where(MentorTrainee.is_active == True)
        query = query.options(joinedload(MentorTrainee.mentor))
        result = await self.session.execute(query)
        return result.scalars().unique().all()

    async def get_active_trainee_ids(self, mentor_id: int, tenant_id: int) -> List[int]:
        """Get IDs of active trainees for a mentor."""
        query = select(MentorTrainee.trainee_id).where(
            and_(
                MentorTrainee.mentor_id == mentor_id,
                MentorTrainee.tenant_id == tenant_id,
                MentorTrainee.is_active == True,
            )
        )
        result = await self.session.execute(query)
        return [row[0] for row in result.fetchall()]

    async def is_mentor_of_trainee(
        self, mentor_id: int, trainee_id: int, tenant_id: int
    ) -> bool:
        """Check if mentor is assigned to trainee (active only)."""
        query = select(MentorTrainee).where(
            and_(
                MentorTrainee.mentor_id == mentor_id,
                MentorTrainee.trainee_id == trainee_id,
                MentorTrainee.tenant_id == tenant_id,
                MentorTrainee.is_active == True,
            )
        )
        result = await self.session.execute(query)
        return result.scalars().first() is not None


class MentorFeedbackRepository(BaseRepository[MentorFeedback]):
    """Repository for mentor feedback."""

    def __init__(self, session: AsyncSession):
        super().__init__(session, MentorFeedback)

    async def get_by_mentor_and_tenant(
        self, mentor_id: int, tenant_id: int, skip: int = 0, limit: int = 100
    ) -> List[MentorFeedback]:
        """Get feedback given by a mentor within a tenant."""
        query = (
            select(MentorFeedback)
            .where(
                and_(
                    MentorFeedback.mentor_id == mentor_id,
                    MentorFeedback.tenant_id == tenant_id,
                )
            )
            .options(joinedload(MentorFeedback.trainee))
            .order_by(MentorFeedback.created_at.desc())
            .offset(skip)
            .limit(limit)
        )
        result = await self.session.execute(query)
        return result.scalars().unique().all()

    async def get_by_id_and_tenant(
        self, feedback_id: int, tenant_id: int
    ) -> Optional[MentorFeedback]:
        """Get feedback by ID within tenant."""
        query = select(MentorFeedback).where(
            and_(
                MentorFeedback.id == feedback_id,
                MentorFeedback.tenant_id == tenant_id,
            )
        )
        result = await self.session.execute(query)
        return result.scalars().first()

    async def count_by_mentor_this_month(
        self, mentor_id: int, tenant_id: int, start_of_month: "datetime"
    ) -> int:
        """Count feedback given by mentor in current month."""
        from sqlalchemy import func
        query = select(func.count(MentorFeedback.id)).where(
            and_(
                MentorFeedback.mentor_id == mentor_id,
                MentorFeedback.tenant_id == tenant_id,
                MentorFeedback.created_at >= start_of_month,
            )
        )
        result = await self.session.execute(query)
        return result.scalar() or 0
