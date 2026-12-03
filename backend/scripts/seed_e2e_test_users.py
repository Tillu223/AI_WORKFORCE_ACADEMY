"""Seed E2E test users and content for Playwright testing.

Creates synthetic test users and content data (learning paths, courses,
modules, lessons, assessments, assignments) for E2E browser testing.
Uses @qatesting.com domain to satisfy email validation.

Usage:
    cd backend
    python -m scripts.seed_e2e_test_users
"""

import asyncio
import json
import os
import sys
from datetime import datetime, timedelta
from pathlib import Path

# Add backend to path
backend_dir = Path(__file__).parent.parent
sys.path.insert(0, str(backend_dir))

from dotenv import load_dotenv
load_dotenv(backend_dir / ".env")

from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy import select, delete
from passlib.context import CryptContext

from app.models.organization import Organization, Tenant
from app.models.user import User, Role
from app.models.learning import LearningPath, Course, Module, Lesson
from app.models.assessment import Assessment, AssessmentQuestion
from app.models.assignment import Assignment, UserAssignment
from app.models.mentor import MentorTrainee, MentorFeedback, FeedbackType
from app.models.support import SupportRequest, SupportRequestStatus, SupportRequestPriority
from app.database import Base

# Password hashing
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# Test user configuration
TEST_USERS = [
    {
        "email": "qa.trainee@qatesting.com",
        "username": "qa_trainee",
        "full_name": "QA Test Trainee",
        "password": "TestPassword123!",
        "role_name": "trainee",
    },
    {
        "email": "qa.mentor@qatesting.com",
        "username": "qa_mentor",
        "full_name": "QA Test Mentor",
        "password": "TestPassword123!",
        "role_name": "mentor",
    },
    {
        "email": "qa.admin@qatesting.com",
        "username": "qa_admin",
        "full_name": "QA Test Admin",
        "password": "TestPassword123!",
        "role_name": "admin",
    },
]


async def get_or_create_org_tenant(session: AsyncSession) -> tuple[Organization, Tenant]:
    """Get or create the QA test organization and tenant."""
    # Check for existing QA tenant
    result = await session.execute(
        select(Tenant).where(Tenant.slug == "qa-testing")
    )
    tenant = result.scalar_one_or_none()

    if tenant:
        result = await session.execute(
            select(Organization).where(Organization.id == tenant.organization_id)
        )
        org = result.scalar_one()
        print(f"Found existing QA tenant: {tenant.slug} (org: {org.name})")
        return org, tenant

    # Create new organization
    org = Organization(
        name="QA Testing Organization",
        description="Organization for E2E testing",
        is_active=True,
    )
    session.add(org)
    await session.flush()

    # Create tenant
    tenant = Tenant(
        organization_id=org.id,
        name="QA Testing Tenant",
        slug="qa-testing",
        description="Tenant for Playwright E2E tests",
        is_active=True,
        max_users=50,
    )
    session.add(tenant)
    await session.flush()

    print(f"Created QA tenant: {tenant.slug} (org: {org.name})")
    return org, tenant


async def get_or_create_role(session: AsyncSession, tenant_id: int, role_name: str) -> Role:
    """Get or create a role for the tenant."""
    result = await session.execute(
        select(Role).where(Role.tenant_id == tenant_id, Role.name == role_name)
    )
    role = result.scalar_one_or_none()

    if role:
        return role

    role = Role(
        tenant_id=tenant_id,
        name=role_name,
        description=f"{role_name.title()} role for QA testing",
        is_system=True,
    )
    session.add(role)
    await session.flush()
    print(f"  Created role: {role_name}")
    return role


async def create_or_update_user(
    session: AsyncSession,
    tenant_id: int,
    email: str,
    username: str,
    full_name: str,
    password: str,
    role: Role,
) -> User:
    """Create or update a test user."""
    result = await session.execute(
        select(User).where(User.email == email)
    )
    user = result.scalar_one_or_none()

    password_hash = pwd_context.hash(password)

    if user:
        # Update existing user
        user.password_hash = password_hash
        user.is_active = True
        user.username = username
        user.full_name = full_name
        if role not in user.roles:
            user.roles.append(role)
        print(f"  Updated user: {email}")
    else:
        # Create new user
        user = User(
            tenant_id=tenant_id,
            email=email,
            username=username,
            full_name=full_name,
            password_hash=password_hash,
            is_active=True,
            is_verified=True,
            roles=[role],
        )
        session.add(user)
        print(f"  Created user: {email}")

    return user


async def seed_content_data(
    session: AsyncSession, tenant_id: int, admin_user_id: int, trainee_user_id: int
) -> None:
    """Create synthetic learning content for E2E testing."""
    print("\nSeeding content data...")

    # --- Learning Paths ---
    lp1 = await _get_or_create(
        session, LearningPath, {"tenant_id": tenant_id, "title": "QA Python Fundamentals Path"},
        defaults={
            "description": "A comprehensive learning path covering Python programming basics for QA testing.",
            "difficulty_level": "beginner",
            "estimated_hours": 40,
            "is_published": True,
            "is_featured": True,
            "created_by": admin_user_id,
        },
    )
    lp2 = await _get_or_create(
        session, LearningPath, {"tenant_id": tenant_id, "title": "QA Advanced Data Science Path"},
        defaults={
            "description": "Advanced data science techniques including ML and statistical analysis.",
            "difficulty_level": "advanced",
            "estimated_hours": 80,
            "is_published": True,
            "is_featured": False,
            "created_by": admin_user_id,
        },
    )
    await session.flush()
    print(f"  Learning paths: {lp1.title} (id={lp1.id}), {lp2.title} (id={lp2.id})")

    # --- Courses ---
    course1 = await _get_or_create(
        session, Course, {"tenant_id": tenant_id, "title": "QA Intro to Python"},
        defaults={
            "learning_path_id": lp1.id,
            "description": "Learn Python from scratch — variables, control flow, and functions.",
            "order": 1,
            "estimated_hours": 20,
            "is_published": True,
            "created_by": admin_user_id,
        },
    )
    course2 = await _get_or_create(
        session, Course, {"tenant_id": tenant_id, "title": "QA Data Structures in Python"},
        defaults={
            "learning_path_id": lp1.id,
            "description": "Lists, dictionaries, sets, and algorithmic thinking.",
            "order": 2,
            "estimated_hours": 20,
            "is_published": True,
            "created_by": admin_user_id,
        },
    )
    course3 = await _get_or_create(
        session, Course, {"tenant_id": tenant_id, "title": "QA Machine Learning Basics"},
        defaults={
            "learning_path_id": lp2.id,
            "description": "Supervised and unsupervised learning with scikit-learn.",
            "order": 1,
            "estimated_hours": 30,
            "is_published": True,
            "created_by": admin_user_id,
        },
    )
    await session.flush()
    print(f"  Courses: {course1.id}, {course2.id}, {course3.id}")

    # --- Modules & Lessons ---
    for course, modules_data in [
        (course1, [
            ("Variables & Types", [
                ("Numbers and Strings", "Learn about integers, floats, and string manipulation in Python."),
                ("Booleans and None", "Understand truthiness, falsy values, and the None type."),
            ]),
            ("Control Flow", [
                ("If/Else Statements", "Conditional logic with if, elif, and else branches."),
                ("Loops", "For loops, while loops, and loop control statements."),
            ]),
        ]),
        (course2, [
            ("Lists and Tuples", [
                ("List Operations", "Creating, indexing, slicing, and iterating over lists."),
                ("Tuple Immutability", "When and why to use tuples instead of lists."),
            ]),
            ("Dictionaries and Sets", [
                ("Dictionary Basics", "Key-value pairs, dictionary methods, and comprehensions."),
                ("Set Operations", "Union, intersection, difference, and practical uses of sets."),
            ]),
        ]),
        (course3, [
            ("Supervised Learning", [
                ("Linear Regression", "Fitting a line to data and making predictions."),
                ("Classification", "Logistic regression and decision trees for classification tasks."),
            ]),
        ]),
    ]:
        for mod_order, (mod_title, lessons_data) in enumerate(modules_data, 1):
            full_mod_title = f"QA {mod_title}"
            module = await _get_or_create(
                session, Module, {"tenant_id": tenant_id, "course_id": course.id, "title": full_mod_title},
                defaults={
                    "description": f"Module covering {mod_title.lower()}.",
                    "order": mod_order,
                    "estimated_hours": 5,
                    "created_by": admin_user_id,
                },
            )
            await session.flush()
            for les_order, (les_title, les_desc) in enumerate(lessons_data, 1):
                full_les_title = f"QA {les_title}"
                await _get_or_create(
                    session, Lesson,
                    {"tenant_id": tenant_id, "module_id": module.id, "title": full_les_title},
                    defaults={
                        "description": les_desc,
                        "content": f"<h2>{les_title}</h2><p>{les_desc}</p><p>This is synthetic QA test content.</p>",
                        "content_type": "text",
                        "order": les_order,
                        "estimated_minutes": 30,
                        "is_published": True,
                        "created_by": admin_user_id,
                    },
                )
    await session.flush()
    print("  Modules and lessons created")

    # --- Assessments with Questions ---
    assessment1 = await _get_or_create(
        session, Assessment, {"tenant_id": tenant_id, "title": "QA Python Basics Quiz"},
        defaults={
            "description": "Test your knowledge of Python fundamentals.",
            "assessment_type": "quiz",
            "total_questions": 3,
            "passing_score": 70,
            "time_limit_minutes": 15,
            "is_published": True,
            "allow_retake": True,
            "max_retakes": 3,
            "created_by": admin_user_id,
        },
    )
    assessment2 = await _get_or_create(
        session, Assessment, {"tenant_id": tenant_id, "title": "QA Data Structures Assessment"},
        defaults={
            "description": "Evaluate your understanding of Python data structures.",
            "assessment_type": "quiz",
            "total_questions": 3,
            "passing_score": 60,
            "time_limit_minutes": 20,
            "is_published": True,
            "allow_retake": True,
            "max_retakes": 2,
            "created_by": admin_user_id,
        },
    )
    await session.flush()
    print(f"  Assessments: {assessment1.id}, {assessment2.id}")

    quiz_questions = [
        (assessment1.id, [
            {
                "question_text": "What is the output of print(type(42))?",
                "question_type": "multiple_choice",
                "options": json.dumps(["<class 'int'>", "<class 'str'>", "<class 'float'>", "<class 'number'>"]),
                "correct_answer": "<class 'int'>",
                "explanation": "42 is an integer literal, so type() returns <class 'int'>.",
                "points": 1,
            },
            {
                "question_text": "Which keyword is used to define a function in Python?",
                "question_type": "multiple_choice",
                "options": json.dumps(["function", "def", "func", "define"]),
                "correct_answer": "def",
                "explanation": "Python uses the 'def' keyword to define functions.",
                "points": 1,
            },
            {
                "question_text": "What does len('hello') return?",
                "question_type": "multiple_choice",
                "options": json.dumps(["4", "5", "6", "Error"]),
                "correct_answer": "5",
                "explanation": "'hello' has 5 characters.",
                "points": 1,
            },
        ]),
        (assessment2.id, [
            {
                "question_text": "Which data structure uses key-value pairs?",
                "question_type": "multiple_choice",
                "options": json.dumps(["List", "Tuple", "Dictionary", "Set"]),
                "correct_answer": "Dictionary",
                "explanation": "Dictionaries store data as key-value pairs.",
                "points": 1,
            },
            {
                "question_text": "What is the time complexity of list.append()?",
                "question_type": "multiple_choice",
                "options": json.dumps(["O(1)", "O(n)", "O(log n)", "O(n^2)"]),
                "correct_answer": "O(1)",
                "explanation": "list.append() is amortized O(1).",
                "points": 1,
            },
            {
                "question_text": "Sets in Python can contain duplicate elements.",
                "question_type": "multiple_choice",
                "options": json.dumps(["True", "False"]),
                "correct_answer": "False",
                "explanation": "Sets automatically remove duplicates.",
                "points": 1,
            },
        ]),
    ]

    for assess_id, questions in quiz_questions:
        for q_order, q_data in enumerate(questions, 1):
            await _get_or_create(
                session, AssessmentQuestion,
                {"tenant_id": tenant_id, "assessment_id": assess_id, "question_text": q_data["question_text"]},
                defaults={**q_data, "order": q_order},
            )
    await session.flush()
    print("  Assessment questions created")

    # --- Assignments ---
    assign1 = await _get_or_create(
        session, Assignment, {"tenant_id": tenant_id, "title": "QA Python Functions Exercise"},
        defaults={
            "description": "Write three Python functions demonstrating different concepts.",
            "instructions": "1. Write a function that calculates factorial recursively.\n"
                           "2. Write a function using list comprehension to filter even numbers.\n"
                           "3. Write a function that returns a dictionary of word frequencies.",
            "assignment_type": "exercise",
            "max_score": 100,
            "due_date": datetime.utcnow() + timedelta(days=14),
            "is_published": True,
            "allow_late_submission": True,
            "late_penalty_percent": 10.0,
            "created_by": admin_user_id,
        },
    )
    assign2 = await _get_or_create(
        session, Assignment, {"tenant_id": tenant_id, "title": "QA Data Analysis Project"},
        defaults={
            "description": "Analyze a sample dataset and produce summary statistics.",
            "instructions": "1. Load the provided CSV data.\n"
                           "2. Calculate mean, median, and standard deviation.\n"
                           "3. Create a brief written summary of your findings.",
            "assignment_type": "project",
            "max_score": 100,
            "due_date": datetime.utcnow() + timedelta(days=21),
            "is_published": True,
            "allow_late_submission": True,
            "late_penalty_percent": 5.0,
            "created_by": admin_user_id,
        },
    )
    await session.flush()
    print(f"  Assignments: {assign1.id}, {assign2.id}")

    # Assign to trainee
    for assignment in [assign1, assign2]:
        result = await session.execute(
            select(UserAssignment).where(
                UserAssignment.user_id == trainee_user_id,
                UserAssignment.assignment_id == assignment.id,
            )
        )
        if not result.scalar_one_or_none():
            ua = UserAssignment(
                user_id=trainee_user_id,
                assignment_id=assignment.id,
                tenant_id=tenant_id,
                status="assigned",
                max_score=assignment.max_score,
            )
            session.add(ua)
            print(f"  Assigned '{assignment.title}' to trainee")

    await session.flush()
    print("  Content seeding complete!")


async def _get_or_create(
    session: AsyncSession, model, lookup: dict, defaults: dict | None = None
):
    """Get existing record or create a new one."""
    stmt = select(model)
    for key, value in lookup.items():
        stmt = stmt.where(getattr(model, key) == value)
    result = await session.execute(stmt)
    instance = result.scalar_one_or_none()
    if instance:
        return instance
    instance = model(**lookup, **(defaults or {}))
    session.add(instance)
    return instance


async def seed_mentor_data(
    session: AsyncSession, tenant_id: int, mentor_user: "User", trainee_user: "User"
) -> None:
    """Create mentor-trainee relationships, feedback, and support requests.

    Phase 10D seed extension with idempotent [SEED-*] identifiers.
    """
    print("\nSeeding mentor/support data (Phase 10D)...")

    # --- Mentor-Trainee Relationship ---
    mentor_trainee = await _get_or_create(
        session, MentorTrainee,
        {"mentor_id": mentor_user.id, "trainee_id": trainee_user.id, "tenant_id": tenant_id},
        defaults={"is_active": True},
    )
    await session.flush()
    print(f"  Mentor-Trainee assignment: mentor={mentor_user.email} -> trainee={trainee_user.email}")

    # --- Mentor Feedback with stable [SEED-FB-NNN] identifiers ---
    feedback_items = [
        {
            "identifier": "[SEED-FB-001]",
            "feedback_type": FeedbackType.PROGRESS,
            "subject": "[SEED-FB-001] Great progress on Python basics",
            "content": "You have shown excellent understanding of variables and control flow. "
                       "Keep up the good work! Focus next on data structures.",
            "is_private": False,
        },
        {
            "identifier": "[SEED-FB-002]",
            "feedback_type": FeedbackType.GENERAL,
            "subject": "[SEED-FB-002] Weekly check-in notes",
            "content": "Discussed career goals and learning path priorities. "
                       "Agreed to focus on Python fundamentals before moving to data science.",
            "is_private": True,
        },
        {
            "identifier": "[SEED-FB-003]",
            "feedback_type": FeedbackType.ASSIGNMENT,
            "subject": "[SEED-FB-003] Feedback on Functions Exercise",
            "content": "Your factorial function is correct but could be optimized. "
                       "Consider adding memoization for better performance.",
            "is_private": False,
        },
    ]

    for fb in feedback_items:
        await _get_or_create(
            session, MentorFeedback,
            {"tenant_id": tenant_id, "mentor_id": mentor_user.id, "subject": fb["subject"]},
            defaults={
                "trainee_id": trainee_user.id,
                "feedback_type": fb["feedback_type"],
                "content": fb["content"],
                "is_private": fb["is_private"],
            },
        )
    await session.flush()
    print(f"  Created {len(feedback_items)} feedback entries with [SEED-FB-NNN] identifiers")

    # --- Support Requests with stable [SEED-SR-NNN] identifiers ---
    support_items = [
        {
            "identifier": "[SEED-SR-001]",
            "subject": "[SEED-SR-001] Help with list comprehensions",
            "content": "I'm struggling to understand nested list comprehensions. "
                       "Could you help me with some examples?",
            "priority": SupportRequestPriority.MEDIUM,
            "status": SupportRequestStatus.OPEN,
        },
        {
            "identifier": "[SEED-SR-002]",
            "subject": "[SEED-SR-002] Assignment deadline extension request",
            "content": "I have a family commitment next week and would like to request "
                       "a 3-day extension on the Python Functions Exercise.",
            "priority": SupportRequestPriority.HIGH,
            "status": SupportRequestStatus.IN_PROGRESS,
        },
        {
            "identifier": "[SEED-SR-003]",
            "subject": "[SEED-SR-003] Clarification on course prerequisites",
            "content": "Before starting the Machine Learning course, should I complete "
                       "the Data Structures course or can I start them in parallel?",
            "priority": SupportRequestPriority.LOW,
            "status": SupportRequestStatus.RESOLVED,
        },
    ]

    for sr in support_items:
        await _get_or_create(
            session, SupportRequest,
            {"tenant_id": tenant_id, "trainee_id": trainee_user.id, "subject": sr["subject"]},
            defaults={
                "mentor_id": mentor_user.id,
                "content": sr["content"],
                "priority": sr["priority"],
                "status": sr["status"],
            },
        )
    await session.flush()
    print(f"  Created {len(support_items)} support requests with [SEED-SR-NNN] identifiers")
    print("  Mentor/support seeding complete!")


async def seed_test_users():
    """Main seeding function."""
    database_url = os.getenv("DATABASE_URL")

    if not database_url:
        print("ERROR: DATABASE_URL not found in environment")
        print("Make sure .env file exists with valid DATABASE_URL")
        sys.exit(1)

    # Convert to async URL if needed
    if database_url.startswith("postgresql://"):
        database_url = database_url.replace("postgresql://", "postgresql+asyncpg://")

    print("=" * 50)
    print("E2E TEST USER & CONTENT SEEDING")
    print("=" * 50)
    print(f"\nConnecting to database...")

    try:
        engine = create_async_engine(database_url, echo=False)
        async_session = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

        async with async_session() as session:
            # Get or create organization and tenant
            org, tenant = await get_or_create_org_tenant(session)

            print(f"\nCreating test users (tenant_id={tenant.id})...")

            # Create users with roles
            created_users = {}
            for user_config in TEST_USERS:
                role = await get_or_create_role(session, tenant.id, user_config["role_name"])
                user = await create_or_update_user(
                    session,
                    tenant.id,
                    user_config["email"],
                    user_config["username"],
                    user_config["full_name"],
                    user_config["password"],
                    role,
                )
                created_users[user_config["role_name"]] = user

            await session.commit()

            # Seed content data
            admin_user = created_users["admin"]
            trainee_user = created_users["trainee"]
            mentor_user = created_users["mentor"]
            await seed_content_data(session, tenant.id, admin_user.id, trainee_user.id)
            await session.commit()

            # Seed mentor/support data (Phase 10D)
            await seed_mentor_data(session, tenant.id, mentor_user, trainee_user)
            await session.commit()

            print("\n" + "=" * 50)
            print("TEST DATA READY")
            print("=" * 50)
            print(f"\nTenant ID: {tenant.id}")
            print(f"Tenant Slug: {tenant.slug}")
            print("\nCredentials:")
            for user_config in TEST_USERS:
                print(f"  - {user_config['email']} / {user_config['password']} ({user_config['role_name']})")

            # Verify users can be authenticated
            print("\nVerifying passwords...")
            for user_config in TEST_USERS:
                result = await session.execute(
                    select(User).where(User.email == user_config["email"])
                )
                user = result.scalar_one()
                if pwd_context.verify(user_config["password"], user.password_hash):
                    print(f"  [OK] {user_config['email']}")
                else:
                    print(f"  [FAIL] {user_config['email']} - password verification failed")

        await engine.dispose()
        print("\nSeeding complete!")

    except Exception as e:
        print(f"\nERROR: {e}")
        print("\nTroubleshooting:")
        print("1. Ensure DATABASE_URL is correct in .env")
        print("2. Ensure database is accessible")
        print("3. Ensure database schema is up to date (run alembic upgrade head)")
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(seed_test_users())
