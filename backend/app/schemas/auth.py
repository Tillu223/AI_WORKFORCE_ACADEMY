"""Authentication schemas."""

from typing import Optional
from pydantic import BaseModel, EmailStr


class TokenResponse(BaseModel):
    """Token response schema."""

    access_token: str
    refresh_token: Optional[str] = None
    token_type: str = "bearer"


class LoginRequest(BaseModel):
    """Login request schema."""

    email: EmailStr
    password: str


class RefreshTokenRequest(BaseModel):
    """Refresh token request schema."""

    refresh_token: str


class RegisterRequest(BaseModel):
    """User registration request schema."""

    email: EmailStr
    username: str
    full_name: str
    password: str
    tenant_id: int
    department: Optional[str] = None
