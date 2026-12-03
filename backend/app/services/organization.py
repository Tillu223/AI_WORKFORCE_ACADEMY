"""Organization services."""

from typing import List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from sqlalchemy import select

from app.models.organization import Tenant
from app.models.user import User
from app.repositories.organization import TenantRepository
from app.schemas.organization import TenantResponse, TenantStatsResponse


class OrganizationService:
    """Service for organization operations."""

    def __init__(self, session: AsyncSession):
        self.session = session
        self.tenant_repo = TenantRepository(session)

    async def get_user_with_tenant(self, user_id: int) -> Optional[User]:
        """Get user with tenant eagerly loaded."""
        result = await self.session.execute(
            select(User)
            .where(User.id == user_id)
            .options(selectinload(User.tenant))
        )
        return result.scalars().first()

    async def get_tenants(
        self, user: User, skip: int = 0, limit: int = 100
    ) -> List[TenantResponse]:
        """Get all tenants in the admin's organization."""
        user_with_tenant = await self.get_user_with_tenant(user.id)
        if not user_with_tenant or not user_with_tenant.tenant:
            return []

        organization_id = user_with_tenant.tenant.organization_id
        if organization_id is None:
            return [TenantResponse(
                id=user_with_tenant.tenant.id,
                name=user_with_tenant.tenant.name,
                slug=user_with_tenant.tenant.slug,
                organization_id=0,
                is_active=user_with_tenant.tenant.is_active,
                created_at=user_with_tenant.tenant.created_at,
            )]

        tenants = await self.tenant_repo.get_by_organization(organization_id, skip, limit)
        return [
            TenantResponse(
                id=t.id,
                name=t.name,
                slug=t.slug,
                organization_id=t.organization_id,
                is_active=t.is_active,
                created_at=t.created_at,
            )
            for t in tenants
        ]

    async def get_tenant_stats(
        self, user: User, tenant_id: int
    ) -> Optional[TenantStatsResponse]:
        """Get aggregate statistics for a specific tenant."""
        user_with_tenant = await self.get_user_with_tenant(user.id)
        if not user_with_tenant or not user_with_tenant.tenant:
            return None

        organization_id = user_with_tenant.tenant.organization_id
        if organization_id is None:
            if tenant_id != user_with_tenant.tenant_id:
                return None
        else:
            tenant = await self.tenant_repo.get_by_id_and_organization(tenant_id, organization_id)
            if not tenant:
                return None

        stats = await self.tenant_repo.get_stats(tenant_id)
        return TenantStatsResponse(**stats)
