"""User service with business logic."""

from datetime import datetime
from typing import Optional
from passlib.context import CryptContext
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.user import User
from app.repositories.user import UserRepository
from app.schemas.user import UserCreate, UserUpdate

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


class UserService:
    """User service for business logic."""

    def __init__(self, session: AsyncSession):
        """Initialize user service."""
        self.repository = UserRepository(session)
        self.session = session

    @staticmethod
    def hash_password(password: str) -> str:
        """Hash password using bcrypt."""
        return pwd_context.hash(password)

    @staticmethod
    def verify_password(plain_password: str, hashed_password: str) -> bool:
        """Verify password against hash."""
        return pwd_context.verify(plain_password, hashed_password)

    async def register_user(
        self, user_create: UserCreate, tenant_id: int
    ) -> User:
        """Register new user with password hashing."""
        if await self.repository.email_exists(user_create.email):
            raise ValueError(f"Email {user_create.email} already exists")

        if await self.repository.username_exists(user_create.username):
            raise ValueError(f"Username {user_create.username} already exists")

        user_data = user_create.model_dump()
        user_data["password_hash"] = self.hash_password(user_data.pop("password"))
        user_data["tenant_id"] = tenant_id
        user_data["is_active"] = True
        user_data["is_verified"] = False

        return await self.repository.create(user_data)

    async def authenticate_user(
        self, email: str, password: str
    ) -> Optional[User]:
        """Authenticate user by email and password."""
        user = await self.repository.get_by_email(email)
        if not user:
            return None

        if not self.verify_password(password, user.password_hash):
            return None

        return user

    async def get_user(self, user_id: int) -> Optional[User]:
        """Get user by ID."""
        return await self.repository.get_by_id(user_id)

    async def update_user(
        self, user_id: int, user_update: UserUpdate
    ) -> Optional[User]:
        """Update user information."""
        update_data = user_update.model_dump(exclude_unset=True)
        return await self.repository.update(user_id, update_data)

    async def deactivate_user(self, user_id: int) -> Optional[User]:
        """Deactivate user account."""
        return await self.repository.update(user_id, {"is_active": False})

    async def verify_user(self, user_id: int) -> Optional[User]:
        """Mark user as verified."""
        return await self.repository.update(
            user_id, {"is_verified": True}
        )

    async def update_last_login(self, user_id: int) -> Optional[User]:
        """Update user's last login timestamp."""
        return await self.repository.update(user_id, {"last_login": datetime.utcnow()})

    async def get_active_users(
        self, tenant_id: int, skip: int = 0, limit: int = 100
    ):
        """Get active users for a tenant."""
        return await self.repository.get_active_users(tenant_id, skip, limit)
