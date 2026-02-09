---
name: auth-skill
description: Implement secure authentication systems including signup, signin, password hashing, JWT tokens, and Better Auth integration.
---

# Authentication Skill

## Instructions
Build a **secure and production-ready authentication system** with the following features:

### 1. **User Signup**
- Validate email and password
- Hash passwords before storing
- Prevent duplicate users
- Store user records securely in database

### 2. **User Signin**
- Verify credentials using hashed passwords
- Handle invalid login attempts
- Return authentication tokens on success

### 3. **Password Hashing**
- Use strong hashing algorithms (bcrypt or argon2)
- Apply proper salt rounds
- Never store plain-text passwords

### 4. **JWT Authentication**
- Generate access tokens on signin
- Include user ID and role in payload
- Set token expiration
- Verify tokens for protected routes

### 5. **Better Auth Integration**
- Configure Better Auth provider
- Support email/password authentication
- Enable session or token-based auth
- Handle refresh tokens if available

### 6. **Security Best Practices**
- Use environment variables for secrets
- Protect routes with middleware
- Return proper HTTP status codes
- Sanitize user input

## Example Code

### Password Hashing (FastAPI)
```python
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def hash_password(password: str):
    return pwd_context.hash(password)

def verify_password(password: str, hashed_password: str):
    return pwd_context.verify(password, hashed_password)
