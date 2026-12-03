"""User management endpoints."""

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
    user_id: int, session: AsyncSession = Depends(get_session)
) -> UserResponse:
    """Get user by ID."""
    service = UserService(session)
    user = await service.get_user(user_id)

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    return user


@router.get("", response_model=list[UserResponse])
async def list_users(
    tenant_id: int,
    skip: int = 0,
    limit: int = 100,
    session: AsyncSession = Depends(get_session),
) -> list[UserResponse]:
    """List active users for a tenant."""
    service = UserService(session)
    users = await service.get_active_users(tenant_id, skip, limit)
    return users


@router.put("/{user_id}", response_model=UserResponse)
async def update_user(
    user_id: int,
    user_update: UserUpdate,
    session: AsyncSession = Depends(get_session),
) -> UserResponse:
    """Update user information."""
    service = UserService(session)
    user = await service.update_user(user_id, user_update)

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    return user


@router.delete("/{user_id}")
async def delete_user(
    user_id: int, session: AsyncSession = Depends(get_session)
) -> dict:
    """Delete user (deactivate)."""
    service = UserService(session)
    user = await service.deactivate_user(user_id)

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    return {"message": "User deactivated successfully"}
