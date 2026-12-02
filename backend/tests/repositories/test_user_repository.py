"""Tests for user repository."""

import pytest
from app.models.user import User
from app.repositories.user import UserRepository


@pytest.mark.asyncio
async def test_create_user(test_session):
    """Test creating a user."""
    repo = UserRepository(test_session)
    user_data = {
        "email": "test@example.com",
        "username": "testuser",
        "full_name": "Test User",
        "password_hash": "hashed_password",
        "tenant_id": 1,
    }
    user = await repo.create(user_data)
    assert user.email == "test@example.com"
    assert user.username == "testuser"


@pytest.mark.asyncio
async def test_get_by_email(test_session):
    """Test getting user by email."""
    repo = UserRepository(test_session)
    user_data = {
        "email": "test@example.com",
        "username": "testuser",
        "full_name": "Test User",
        "password_hash": "hashed_password",
        "tenant_id": 1,
    }
    created_user = await repo.create(user_data)
    fetched_user = await repo.get_by_email("test@example.com")
    assert fetched_user.id == created_user.id


@pytest.mark.asyncio
async def test_email_exists(test_session):
    """Test email existence check."""
    repo = UserRepository(test_session)
    user_data = {
        "email": "test@example.com",
        "username": "testuser",
        "full_name": "Test User",
        "password_hash": "hashed_password",
        "tenant_id": 1,
    }
    await repo.create(user_data)
    assert await repo.email_exists("test@example.com") is True
    assert await repo.email_exists("notfound@example.com") is False
