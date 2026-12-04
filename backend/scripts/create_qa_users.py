"""Create QA test users with proper password hashes for E2E testing."""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from passlib.context import CryptContext
import sqlite3

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

TEST_PASSWORD = "TestPassword123!"
password_hash = pwd_context.hash(TEST_PASSWORD)

print(f"Password hash generated for '{TEST_PASSWORD}'")
print(f"Hash: {password_hash[:50]}...")

db_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "app.db")

if not os.path.exists(db_path):
    print(f"\nDatabase not found at {db_path}")
    print("Looking for database...")

    for root, dirs, files in os.walk(os.path.dirname(os.path.dirname(__file__))):
        for f in files:
            if f.endswith('.db'):
                print(f"  Found: {os.path.join(root, f)}")
    sys.exit(1)

print(f"\nConnecting to database: {db_path}")
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='users'")
if not cursor.fetchone():
    print("No 'users' table found!")
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
    tables = cursor.fetchall()
    print(f"Available tables: {[t[0] for t in tables]}")
    conn.close()
    sys.exit(1)

test_users = [
    ("qa.trainee@qatesting.com", "qa_trainee", "QA Test Trainee", "trainee"),
    ("qa.mentor@qatesting.com", "qa_mentor", "QA Test Mentor", "mentor"),
    ("qa.admin@qatesting.com", "qa_admin", "QA Test Admin", "admin"),
]

for email, username, full_name, role in test_users:
    cursor.execute("SELECT id FROM users WHERE email = ?", (email,))
    existing = cursor.fetchone()

    if existing:
        cursor.execute(
            "UPDATE users SET password_hash = ? WHERE email = ?",
            (password_hash, email)
        )
        print(f"Updated password for {email}")
    else:
        try:
            cursor.execute("""
                INSERT INTO users (email, username, full_name, password_hash, is_active, tenant_id)
                VALUES (?, ?, ?, ?, 1, 1)
            """, (email, username, full_name, password_hash))
            print(f"Created user: {email}")
        except sqlite3.IntegrityError as e:
            print(f"Could not create {email}: {e}")

conn.commit()

print("\n--- Verification ---")
for email, _, _, _ in test_users:
    cursor.execute("SELECT id, email, username, is_active FROM users WHERE email = ?", (email,))
    user = cursor.fetchone()
    if user:
        print(f"  {user[1]} (id={user[0]}, active={user[3]})")
    else:
        print(f"  {email}: NOT FOUND")

conn.close()
print("\nDone!")
