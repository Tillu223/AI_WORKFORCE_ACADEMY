"""Organization and tenant endpoints.

Phase 10D Implementation:
- All endpoints require admin role and authentication
- User/tenant identity derived from get_current_user dependency
- Organization-scoped access: admins see tenants in their organization
- Never trust client-supplied user_id or tenant_id
"""

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_session
from app.models.user import User
from app.services.organization import OrganizationService
from app.auth.dependencies import get_current_user, require_admin
from app.schemas.organization import TenantResponse, TenantStatsResponse

router = APIRouter(prefix="/organizations", tags=["organizations"])


@router.get("/tenants", response_model=list[TenantResponse])
async def list_tenants(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    current_user: User = Depends(require_admin),
    session: AsyncSession = Depends(get_session),
):
    """List tenants in authenticated admin's organization.

    Security: Requires admin role. Organization derived from admin's tenant.
    """
    service = OrganizationService(session)
    return await service.get_tenants(current_user, skip, limit)


@router.get("/tenants/{tenant_id}/stats", response_model=TenantStatsResponse)
async def get_tenant_stats(
    tenant_id: int,
    current_user: User = Depends(require_admin),
    session: AsyncSession = Depends(get_session),
):
    """Get aggregate statistics for a specific tenant.

    Security: Requires admin role. Can only access tenants in own organization.
    """
    service = OrganizationService(session)
    stats = await service.get_tenant_stats(current_user, tenant_id)
    if not stats:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Tenant not found or not in your organization",
        )
    return stats
