"""User schemas."""

from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, EmailStr


class UserBase(BaseModel):
    """Base user schema."""

    email: EmailStr
    username: str
    full_name: str
    department: Optional[str] = None


class UserCreate(UserBase):
    """User creation schema."""

    password: str


class UserUpdate(BaseModel):
    """User update schema."""

    full_name: Optional[str] = None
    bio: Optional[str] = None
    avatar_url: Optional[str] = None
    department: Optional[str] = None


class RoleResponse(BaseModel):
    """Role response schema."""

    id: int
    name: str
    description: Optional[str] = None

    class Config:
        """Pydantic config."""

        from_attributes = True


class UserResponse(UserBase):
    """User response schema."""

    id: int
    is_active: bool
    is_verified: bool
    created_at: datetime
    updated_at: datetime
    last_login: Optional[datetime] = None

    class Config:
        """Pydantic config."""

        from_attributes = True


class UserWithRolesResponse(UserBase):
    """User response schema with roles and tenant_id."""

    id: int
    tenant_id: int
    is_active: bool
    is_verified: bool
    roles: List[RoleResponse] = []
    created_at: datetime
    updated_at: datetime
    last_login: Optional[datetime] = None

    class Config:
        """Pydantic config."""

        from_attributes = True
