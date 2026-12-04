"""Security-focused pytest fixtures for E2E security testing."""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.user import User, Role


@pytest.fixture
async def unauthorized_session(test_session: AsyncSession):
    """Fixture providing a session without authentication context."""
    return test_session


@pytest.fixture
async def cross_tenant_user(test_session: AsyncSession):
    """Fixture providing a user from a different tenant for isolation testing."""
    from app.models.organization import Organization, Tenant

    # Create a second organization and tenant
    org2 = Organization(name="Test Org 2", is_active=True)
    test_session.add(org2)
    await test_session.flush()

    tenant2 = Tenant(
        organization_id=org2.id,
        name="Test Tenant 2",
        slug="test-tenant-2",
        is_active=True,
    )
    test_session.add(tenant2)
    await test_session.flush()

    # Create a role in the second tenant
    role2 = Role(tenant_id=tenant2.id, name="student", is_system=True)
    test_session.add(role2)
    await test_session.flush()

    # Create user in second tenant
    user2 = User(
        tenant_id=tenant2.id,
        email="cross_tenant_user@test.com",
        username="cross_tenant_user",
        full_name="Cross Tenant User",
        password_hash="$2b$12$dummy",
        is_active=True,
        roles=[role2],
    )
    test_session.add(user2)
    await test_session.commit()

    return user2


@pytest.fixture
async def admin_user(test_session: AsyncSession):
    """Fixture providing an admin user."""
    from app.models.organization import Organization, Tenant

    # Get the test tenant
    tenant = (await test_session.execute(
        __import__("sqlalchemy").select(Tenant).limit(1)
    )).scalar()

    # Get or create admin role
    admin_role = (await test_session.execute(
        __import__("sqlalchemy").select(Role).filter(Role.tenant_id == tenant.id, Role.name == "admin")
    )).scalar()

    if not admin_role:
        admin_role = Role(tenant_id=tenant.id, name="admin", is_system=True)
        test_session.add(admin_role)
        await test_session.flush()

    admin = User(
        tenant_id=tenant.id,
        email="admin@test.com",
        username="admin",
        full_name="Test Admin",
        password_hash="$2b$12$dummy",
        is_active=True,
        roles=[admin_role],
    )
    test_session.add(admin)
    await test_session.commit()

    return admin


@pytest.fixture
async def inactive_user(test_session: AsyncSession):
    """Fixture providing an inactive user."""
    from app.models.organization import Tenant

    tenant = (await test_session.execute(
        __import__("sqlalchemy").select(Tenant).limit(1)
    )).scalar()

    student_role = (await test_session.execute(
        __import__("sqlalchemy").select(Role).filter(Role.tenant_id == tenant.id, Role.name == "student")
    )).scalar()

    inactive = User(
        tenant_id=tenant.id,
        email="inactive@test.com",
        username="inactive",
        full_name="Inactive User",
        password_hash="$2b$12$dummy",
        is_active=False,
        roles=[student_role],
    )
    test_session.add(inactive)
    await test_session.commit()

    return inactive
