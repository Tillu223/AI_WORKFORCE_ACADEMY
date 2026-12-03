"""User management endpoints.

Phase 9A Security Remediation:
- All endpoints require authentication via JWT token
- User identity derived from get_current_user dependency
- Tenant isolation enforced - users can only access/modify users within their tenant
- Admin role required for user management operations (list, update, delete)
"""

from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_session
from app.schemas.user import UserResponse, UserUpdate, UserWithRolesResponse
from app.services.user import UserService
from app.auth.dependencies import get_current_user
from app.models.user import User
from app.repositories.user import UserRepository

router = APIRouter(prefix="/users", tags=["users"])


def require_admin(current_user: User = Depends(get_current_user)) -> User:
    """Verify user has admin role."""
    has_admin = any(role.name in ("admin", "hr") for role in current_user.roles)
    if not has_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin or HR role required for this operation",
        )
    return current_user


@router.get("/me", response_model=UserWithRolesResponse)
async def get_current_user_profile(
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
) -> UserWithRolesResponse:
    """Get the current authenticated user's profile with roles."""
    repo = UserRepository(session)
    user_with_roles = await repo.get_with_roles(current_user.id)

    if not user_with_roles:
        raise HTTPException(status_code=404, detail="User not found")

    return user_with_roles


@router.get("/{user_id}", response_model=UserResponse)
async def get_user(
    user_id: int,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
) -> UserResponse:
    """Get user by ID.

    Security: Requires authentication. Users can only view users within their tenant.
    """
    service = UserService(session)
    user = await service.get_user(user_id)

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    # Tenant isolation: prevent cross-tenant access
    if user.tenant_id != current_user.tenant_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied: user belongs to different tenant",
        )

    return user


@router.get("", response_model=list[UserResponse])
async def list_users(
    skip: int = 0,
    limit: int = 100,
    current_user: User = Depends(require_admin),
    session: AsyncSession = Depends(get_session),
) -> list[UserResponse]:
    """List active users for the authenticated user's tenant.

    Security: Requires admin or HR role. Tenant ID derived from JWT.
    """
    service = UserService(session)
    users = await service.get_active_users(current_user.tenant_id, skip, limit)
    return users


@router.put("/{user_id}", response_model=UserResponse)
async def update_user(
    user_id: int,
    user_update: UserUpdate,
    current_user: User = Depends(require_admin),
    session: AsyncSession = Depends(get_session),
) -> UserResponse:
    """Update user information.

    Security: Requires admin or HR role. Can only update users within own tenant.
    """
    service = UserService(session)

    # First check if target user exists and is in same tenant
    target_user = await service.get_user(user_id)
    if not target_user:
        raise HTTPException(status_code=404, detail="User not found")

    if target_user.tenant_id != current_user.tenant_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied: user belongs to different tenant",
        )

    user = await service.update_user(user_id, user_update)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    return user


@router.delete("/{user_id}")
async def delete_user(
    user_id: int,
    current_user: User = Depends(require_admin),
    session: AsyncSession = Depends(get_session),
) -> dict:
    """Delete user (deactivate).

    Security: Requires admin or HR role. Can only delete users within own tenant.
    Cannot delete yourself.
    """
    # Prevent self-deletion
    if user_id == current_user.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot delete your own account",
        )

    service = UserService(session)

    # First check if target user exists and is in same tenant
    target_user = await service.get_user(user_id)
    if not target_user:
        raise HTTPException(status_code=404, detail="User not found")

    if target_user.tenant_id != current_user.tenant_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied: user belongs to different tenant",
        )

    user = await service.deactivate_user(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    return {"message": "User deactivated successfully"}
