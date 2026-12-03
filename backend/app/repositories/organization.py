"""Organization and tenant repository."""

from typing import List, Optional
from sqlalchemy import select, and_, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories.base import BaseRepository
from app.models.organization import Tenant
from app.models.user import User
from app.models.learning import Course, LearningPath
from app.models.document import Document


class TenantRepository(BaseRepository[Tenant]):
    """Repository for tenants (read-only operations for Phase 10D)."""

    def __init__(self, session: AsyncSession):
        super().__init__(session, Tenant)

    async def get_by_organization(
        self, organization_id: int, skip: int = 0, limit: int = 100
    ) -> List[Tenant]:
        """Get all tenants in an organization."""
        query = (
            select(Tenant)
            .where(Tenant.organization_id == organization_id)
            .order_by(Tenant.name)
            .offset(skip)
            .limit(limit)
        )
        result = await self.session.execute(query)
        return result.scalars().all()

    async def get_by_id_and_organization(
        self, tenant_id: int, organization_id: int
    ) -> Optional[Tenant]:
        """Get tenant by ID if it belongs to the organization."""
        query = select(Tenant).where(
            and_(
                Tenant.id == tenant_id,
                Tenant.organization_id == organization_id,
            )
        )
        result = await self.session.execute(query)
        return result.scalars().first()

    async def get_stats(self, tenant_id: int) -> dict:
        """Get aggregate statistics for a tenant."""
        total_users = await self.session.execute(
            select(func.count(User.id)).where(User.tenant_id == tenant_id)
        )
        active_users = await self.session.execute(
            select(func.count(User.id)).where(
                and_(User.tenant_id == tenant_id, User.is_active == True)
            )
        )
        total_courses = await self.session.execute(
            select(func.count(Course.id)).where(Course.tenant_id == tenant_id)
        )
        total_learning_paths = await self.session.execute(
            select(func.count(LearningPath.id)).where(LearningPath.tenant_id == tenant_id)
        )
        total_documents = await self.session.execute(
            select(func.count(Document.id)).where(Document.tenant_id == tenant_id)
        )

        return {
            "tenant_id": tenant_id,
            "total_users": total_users.scalar() or 0,
            "active_users": active_users.scalar() or 0,
            "total_courses": total_courses.scalar() or 0,
            "total_learning_paths": total_learning_paths.scalar() or 0,
            "total_documents": total_documents.scalar() or 0,
        }
