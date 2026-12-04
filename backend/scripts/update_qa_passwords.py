"""Update QA test user passwords in PostgreSQL database."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from passlib.context import CryptContext
import psycopg2
from urllib.parse import urlparse, unquote

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

TEST_PASSWORD = "TestPassword123!"
password_hash = pwd_context.hash(TEST_PASSWORD)

print(f"Password hash generated for '{TEST_PASSWORD}'")
print(f"Hash: {password_hash[:50]}...")

from dotenv import load_dotenv
load_dotenv()

database_url = os.getenv("DATABASE_URL")
if not database_url:
    print("DATABASE_URL not found in environment!")
    sys.exit(1)

parsed = urlparse(database_url)
db_config = {
    'host': parsed.hostname,
    'port': parsed.port or 5432,
    'database': parsed.path[1:],
    'user': parsed.username,
    'password': unquote(parsed.password) if parsed.password else None
}

print(f"\nConnecting to PostgreSQL at {db_config['host']}...")

try:
    conn = psycopg2.connect(**db_config)
    cursor = conn.cursor()
    print("Connected!")

    test_users = [
        "qa.trainee@qatesting.com",
        "qa.mentor@qatesting.com",
        "qa.admin@qatesting.com",
    ]

    for email in test_users:
        cursor.execute(
            "UPDATE users SET password_hash = %s WHERE email = %s",
            (password_hash, email)
        )
        if cursor.rowcount > 0:
            print(f"Updated password for {email}")
        else:
            print(f"User {email} not found")

    conn.commit()

    print("\n--- Verification ---")
    for email in test_users:
        cursor.execute(
            "SELECT id, email, username, is_active FROM users WHERE email = %s",
            (email,)
        )
        user = cursor.fetchone()
        if user:
            print(f"  {user[1]} (id={user[0]}, active={user[3]})")
        else:
            print(f"  {email}: NOT FOUND")

    cursor.close()
    conn.close()
    print("\nDone!")

except Exception as e:
    print(f"Error: {e}")
    sys.exit(1)
