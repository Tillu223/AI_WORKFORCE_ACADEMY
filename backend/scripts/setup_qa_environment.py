"""Setup QA test environment with proper user accounts and roles."""

import sys
import os
import asyncio
from typing import Optional

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from sqlalchemy import select, delete
from passlib.context import CryptContext
from app.database import Base
from app.models.organization import Organization, Tenant
from app.models.user import User, Role
from app.config import settings

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
TEST_PASSWORD = "TestPassword123!"

QA_USERS = [
    {
        "email": "qa.admin@qatesting.com",
        "username": "qa_admin",
        "full_name": "QA Test Admin",
        "role": "admin",
    },
    {
        "email": "qa.mentor@qatesting.com",
        "username": "qa_mentor",
        "full_name": "QA Test Mentor",
        "role": "mentor",
    },
    {
        "email": "qa.trainee@qatesting.com",
        "username": "qa_trainee",
        "full_name": "QA Test Trainee",
        "role": "trainee",
    },
]


async def setup_qa_environment():
    """Setup QA environment with users, organizations, and tenants."""
    print("Setting up QA Environment...")
    print("=" * 60)

    # Connect to database
    engine = create_async_engine(settings.DATABASE_URL, echo=False)
    async_session = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async with async_session() as session:
        try:
            # Create or get QA Organization
            print("\n1. Setting up Organization...")
            org = await session.execute(
                select(Organization).filter(Organization.name == "QA Testing Organization")
            )
            org = org.scalar()

            if not org:
                org = Organization(
                    name="QA Testing Organization",
                    description="Organization for QA testing purposes",
                    is_active=True,
                )
                session.add(org)
                await session.flush()
                print(f"   Created organization: {org.name} (id={org.id})")
            else:
                print(f"   Organization exists: {org.name} (id={org.id})")

            # Create or get QA Tenant
            print("\n2. Setting up Tenant...")
            tenant = await session.execute(
                select(Tenant).filter(
                    Tenant.organization_id == org.id, Tenant.slug == "qa-testing"
                )
            )
            tenant = tenant.scalar()

            if not tenant:
                tenant = Tenant(
                    organization_id=org.id,
                    name="QA Testing Tenant",
                    slug="qa-testing",
                    description="Tenant for QA testing purposes",
                    is_active=True,
                )
                session.add(tenant)
                await session.flush()
                print(f"   Created tenant: {tenant.name} (id={tenant.id})")
            else:
                print(f"   Tenant exists: {tenant.name} (id={tenant.id})")

            # Create or get roles
            print("\n3. Setting up Roles...")
            roles_map = {}
            role_names = ["admin", "mentor", "trainee"]

            for role_name in role_names:
                role = await session.execute(
                    select(Role).filter(
                        Role.tenant_id == tenant.id, Role.name == role_name
                    )
                )
                role = role.scalar()

                if not role:
                    role = Role(
                        tenant_id=tenant.id,
                        name=role_name,
                        description=f"{role_name.capitalize()} role for QA testing",
                        is_system=True,
                    )
                    session.add(role)
                    await session.flush()
                    print(f"   Created role: {role_name}")
                else:
                    print(f"   Role exists: {role_name}")

                roles_map[role_name] = role

            # Create or update QA users
            print("\n4. Setting up QA Users...")
            password_hash = pwd_context.hash(TEST_PASSWORD)

            for user_info in QA_USERS:
                user = await session.execute(
                    select(User).filter(User.email == user_info["email"])
                )
                user = user.scalar()

                role = roles_map[user_info["role"]]

                if user:
                    user.password_hash = password_hash
                    user.is_active = True
                    user.tenant_id = tenant.id
                    user.roles = [role]
                    print(f"   Updated user: {user_info['email']}")
                else:
                    user = User(
                        tenant_id=tenant.id,
                        email=user_info["email"],
                        username=user_info["username"],
                        full_name=user_info["full_name"],
                        password_hash=password_hash,
                        is_active=True,
                        roles=[role],
                    )
                    session.add(user)
                    print(f"   Created user: {user_info['email']}")

            await session.commit()

            # Verify setup
            print("\n5. Verification...")
            for user_info in QA_USERS:
                user = await session.execute(
                    select(User).filter(User.email == user_info["email"])
                )
                user = user.scalar()
                if user:
                    role = user.roles[0].name if user.roles else "no role"
                    print(f"   ✓ {user_info['email']} (role={role}, active={user.is_active})")
                else:
                    print(f"   ✗ {user_info['email']} NOT FOUND")

            print("\n" + "=" * 60)
            print("QA Environment Setup Complete!")
            print(f"\nTest Credentials:")
            print(f"  Password: {TEST_PASSWORD}")
            print(f"\nQA Users:")
            for user_info in QA_USERS:
                print(f"  - {user_info['email']}")
            print(f"\nOrganization: {org.name}")
            print(f"Tenant: {tenant.name}")

        except Exception as e:
            print(f"\n✗ Error setting up QA environment: {e}")
            await session.rollback()
            raise
        finally:
            await engine.dispose()


if __name__ == "__main__":
    asyncio.run(setup_qa_environment())
