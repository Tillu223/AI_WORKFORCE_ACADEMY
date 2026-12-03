"""Support request repository."""

from typing import List, Optional
from sqlalchemy import select, and_, or_
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload

from app.repositories.base import BaseRepository
from app.models.support import SupportRequest


class SupportRequestRepository(BaseRepository[SupportRequest]):
    """Repository for support requests."""

    def __init__(self, session: AsyncSession):
        super().__init__(session, SupportRequest)

    async def get_by_mentor_and_tenant(
        self, mentor_id: int, tenant_id: int, trainee_ids: List[int], skip: int = 0, limit: int = 100
    ) -> List[SupportRequest]:
        """Get support requests for mentor's trainees within a tenant."""
        if not trainee_ids:
            return []
        query = (
            select(SupportRequest)
            .where(
                and_(
                    SupportRequest.tenant_id == tenant_id,
                    or_(
                        SupportRequest.mentor_id == mentor_id,
                        and_(
                            SupportRequest.trainee_id.in_(trainee_ids),
                            SupportRequest.mentor_id.is_(None),
                        ),
                    ),
                )
            )
            .options(joinedload(SupportRequest.trainee))
            .order_by(SupportRequest.created_at.desc())
            .offset(skip)
            .limit(limit)
        )
        result = await self.session.execute(query)
        return result.scalars().unique().all()

    async def get_by_trainee_and_tenant(
        self, trainee_id: int, tenant_id: int, skip: int = 0, limit: int = 100
    ) -> List[SupportRequest]:
        """Get support requests created by a trainee."""
        query = (
            select(SupportRequest)
            .where(
                and_(
                    SupportRequest.trainee_id == trainee_id,
                    SupportRequest.tenant_id == tenant_id,
                )
            )
            .options(joinedload(SupportRequest.mentor))
            .order_by(SupportRequest.created_at.desc())
            .offset(skip)
            .limit(limit)
        )
        result = await self.session.execute(query)
        return result.scalars().unique().all()

    async def get_by_id_and_tenant(
        self, request_id: int, tenant_id: int
    ) -> Optional[SupportRequest]:
        """Get support request by ID within tenant."""
        query = (
            select(SupportRequest)
            .where(
                and_(
                    SupportRequest.id == request_id,
                    SupportRequest.tenant_id == tenant_id,
                )
            )
            .options(
                joinedload(SupportRequest.trainee),
                joinedload(SupportRequest.mentor),
            )
        )
        result = await self.session.execute(query)
        return result.scalars().first()

    async def get_unassigned_for_trainee(
        self, trainee_id: int, tenant_id: int
    ) -> List[SupportRequest]:
        """Get unassigned support requests for a trainee."""
        query = select(SupportRequest).where(
            and_(
                SupportRequest.trainee_id == trainee_id,
                SupportRequest.tenant_id == tenant_id,
                SupportRequest.mentor_id.is_(None),
            )
        )
        result = await self.session.execute(query)
        return result.scalars().all()
