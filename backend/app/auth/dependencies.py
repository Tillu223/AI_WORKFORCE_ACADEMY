"""Authentication dependencies for FastAPI."""

from typing import Optional
from fastapi import Depends, HTTPException, status, Header
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_session
from app.models.user import User
from app.repositories.user import UserRepository
from app.security import verify_token


async def get_current_user(
    authorization: Optional[str] = Header(None),
    session: AsyncSession = Depends(get_session),
) -> User:
    """Extract and validate authenticated user from JWT token."""
    if not authorization:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing authorization header",
        )

    try:
        scheme, token = authorization.split()
        if scheme.lower() != "bearer":
            raise ValueError("Invalid scheme")
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authorization header format",
        )

    payload = verify_token(token)
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
        )

    user_id = payload.get("sub")
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token payload",
        )

    try:
        user_id = int(user_id)
    except (ValueError, TypeError):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid user ID in token",
        )

    repo = UserRepository(session)
    user = await repo.get_with_roles(user_id)

    if not user or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found or inactive",
        )

    return user


async def require_role(
    required_role: str,
    current_user: User = Depends(get_current_user),
) -> User:
    """Verify user has required role."""
    has_role = any(role.name == required_role for role in current_user.roles)
    if not has_role:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"User does not have {required_role} role",
        )
    return current_user


def require_mentor(current_user: User = Depends(get_current_user)) -> User:
    """Verify user has mentor role within their tenant (tenant-scoped)."""
    if not any(
        role.name == "mentor" and role.tenant_id == current_user.tenant_id
        for role in current_user.roles
    ):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Mentor role required",
        )
    return current_user


def require_admin(current_user: User = Depends(get_current_user)) -> User:
    """Verify user has admin role within their tenant (tenant-scoped)."""
    if not any(
        role.name == "admin" and role.tenant_id == current_user.tenant_id
        for role in current_user.roles
    ):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin role required",
        )
    return current_user


def require_trainee(current_user: User = Depends(get_current_user)) -> User:
    """Verify user has trainee role within their tenant (tenant-scoped)."""
    if not any(
        role.name == "trainee" and role.tenant_id == current_user.tenant_id
        for role in current_user.roles
    ):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Trainee role required",
        )
    return current_user
