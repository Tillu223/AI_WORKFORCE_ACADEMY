"""User repository for database access."""

from typing import Optional
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.user import User
from app.repositories.base import BaseRepository


class UserRepository(BaseRepository[User]):
    """User-specific repository with custom queries."""

    def __init__(self, session: AsyncSession):
        """Initialize user repository."""
        super().__init__(session, User)

    async def get_by_email(self, email: str) -> Optional[User]:
        """Get user by email."""
        result = await self.session.execute(
            select(self.model).where(self.model.email == email)
        )
        return result.scalars().first()

    async def get_by_username(self, username: str) -> Optional[User]:
        """Get user by username."""
        result = await self.session.execute(
            select(self.model).where(self.model.username == username)
        )
        return result.scalars().first()

    async def get_active_users(self, tenant_id: int, skip: int = 0, limit: int = 100):
        """Get active users for a tenant."""
        result = await self.session.execute(
            select(self.model)
            .where(self.model.tenant_id == tenant_id)
            .where(self.model.is_active == True)
            .offset(skip)
            .limit(limit)
        )
        return result.scalars().all()

    async def email_exists(self, email: str) -> bool:
        """Check if email exists."""
        result = await self.session.execute(
            select(self.model).where(self.model.email == email)
        )
        return result.scalars().first() is not None

    async def username_exists(self, username: str) -> bool:
        """Check if username exists."""
        result = await self.session.execute(
            select(self.model).where(self.model.username == username)
        )
        return result.scalars().first() is not None

    async def get_with_roles(self, user_id: int) -> Optional[User]:
        """Get user by ID with roles eagerly loaded."""
        from sqlalchemy.orm import selectinload
        result = await self.session.execute(
            select(self.model)
            .options(selectinload(self.model.roles))
            .where(self.model.id == user_id)
        )
        return result.scalars().first()
