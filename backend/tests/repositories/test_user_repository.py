"""Tests for user repository."""

import pytest
from sqlalchemy import delete
from app.models.user import User
from app.repositories.user import UserRepository


@pytest.fixture
async def clean_users(test_session):
    """Clear user data before test."""
    await test_session.execute(delete(User))
    await test_session.commit()
    return test_session


@pytest.mark.asyncio
async def test_create_user(clean_users):
    """Test creating a user."""
    repo = UserRepository(clean_users)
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
async def test_get_by_email(clean_users):
    """Test getting user by email."""
    repo = UserRepository(clean_users)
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
async def test_email_exists(clean_users):
    """Test email existence check."""
    repo = UserRepository(clean_users)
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
