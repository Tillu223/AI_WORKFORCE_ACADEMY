"""Pytest configuration and fixtures."""

import pytest
import asyncio
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy import delete
from app.database import Base
from app.config import settings
from app.models.organization import Organization, Tenant
from app.models.user import User, Role

TEST_DATABASE_URL = "sqlite+aiosqlite:///:memory:"


@pytest.fixture(scope="session")
def event_loop():
    """Create event loop for tests."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture(scope="session")
async def test_engine():
    """Create test database engine."""
    engine = create_async_engine(
        TEST_DATABASE_URL,
        echo=False,
        connect_args={"check_same_thread": False},
        pool_pre_ping=True,
    )

    async with engine.begin() as conn:
        await conn.exec_driver_sql("PRAGMA foreign_keys=ON")
        await conn.run_sync(Base.metadata.create_all)

    yield engine

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
    await engine.dispose()


@pytest.fixture
async def test_session(test_engine):
    """Create test database session."""
    async_session_maker = async_sessionmaker(test_engine, class_=AsyncSession, expire_on_commit=False)
    async with async_session_maker() as session:
        # Create default tenant and organization for tests
        await session.execute(delete(Tenant))
        await session.execute(delete(Organization))
        await session.commit()

        org = Organization(name="Test Org", is_active=True)
        session.add(org)
        await session.flush()

        tenant = Tenant(
            organization_id=org.id,
            name="Test Tenant",
            slug="test-tenant",
            is_active=True,
        )
        session.add(tenant)
        await session.flush()

        # Create default roles for tests
        instructor_role = Role(tenant_id=tenant.id, name="instructor", is_system=True)
        student_role = Role(tenant_id=tenant.id, name="student", is_system=True)
        session.add_all([instructor_role, student_role])
        await session.flush()

        # Create default users for tests
        default_user = User(
            tenant_id=tenant.id,
            email="user@test.com",
            username="user",
            full_name="Test User",
            password_hash="$2b$12$dummy",
            is_active=True,
            roles=[instructor_role],
        )
        session.add(default_user)
        await session.commit()

        yield session
        await session.rollback()
