"""Tests for user service."""

import pytest
from app.schemas.user import UserCreate
from app.services.user import UserService


@pytest.mark.asyncio
async def test_register_user(test_session):
    """Test user registration."""
    service = UserService(test_session)
    user_create = UserCreate(
        email="newuser@example.com",
        username="newuser",
        full_name="New User",
        password="securepassword123",
    )
    user = await service.register_user(user_create, tenant_id=1)
    assert user.email == "newuser@example.com"
    assert user.is_active is True
    assert user.is_verified is False


@pytest.mark.asyncio
async def test_register_duplicate_email(test_session):
    """Test registering with duplicate email."""
    service = UserService(test_session)
    user_create = UserCreate(
        email="duplicate@example.com",
        username="user1",
        full_name="User One",
        password="password123",
    )
    await service.register_user(user_create, tenant_id=1)

    with pytest.raises(ValueError, match="already exists"):
        await service.register_user(user_create, tenant_id=1)


@pytest.mark.asyncio
async def test_authenticate_user(test_session):
    """Test user authentication."""
    service = UserService(test_session)
    user_create = UserCreate(
        email="auth@example.com",
        username="authuser",
        full_name="Auth User",
        password="correctpassword",
    )
    await service.register_user(user_create, tenant_id=1)

    user = await service.authenticate_user("auth@example.com", "correctpassword")
    assert user is not None
    assert user.email == "auth@example.com"


@pytest.mark.asyncio
async def test_authenticate_wrong_password(test_session):
    """Test authentication with wrong password."""
    service = UserService(test_session)
    user_create = UserCreate(
        email="wrongpass@example.com",
        username="wronguser",
        full_name="Wrong Pass User",
        password="correctpassword",
    )
    await service.register_user(user_create, tenant_id=1)

    user = await service.authenticate_user("wrongpass@example.com", "wrongpassword")
    assert user is None
