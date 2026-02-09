import sqlite3
import uuid
from datetime import datetime
import bcrypt

# Connect to the SQLite database
conn = sqlite3.connect('todo_app.db')
cursor = conn.cursor()

# Manually hash a test password using bcrypt directly
password = "TestPass123!"
salt = bcrypt.gensalt()
hashed_password = bcrypt.hashpw(password.encode('utf-8'), salt)

# Create a test user
user_id = str(uuid.uuid4())
email = "test@example.com"
created_at = datetime.utcnow()
updated_at = datetime.utcnow()

# Insert the user
cursor.execute("""
    INSERT OR IGNORE INTO users (id, email, password_hash, created_at, updated_at)
    VALUES (?, ?, ?, ?, ?)
""", (user_id, email, hashed_password, created_at, updated_at))

conn.commit()
conn.close()

print(f"Test user created with ID: {user_id}")
print("Email: test@example.com")
print("Password: TestPass123!")