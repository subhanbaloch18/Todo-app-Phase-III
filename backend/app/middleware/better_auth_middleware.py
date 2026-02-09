"""
Custom middleware to work with Better Auth session tokens
"""
from fastapi import Request, HTTPException, status, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlmodel import Session, select
from uuid import UUID
from typing import Optional
import jwt
from ..database import get_session
from ..models.user import User
from ..config import settings

security = HTTPBearer()

def verify_better_auth_token(token: str) -> Optional[dict]:
    """
    Verify a Better Auth JWT token
    This is a simplified version - in practice, you'd need to verify with Better Auth's algorithm
    """
    try:
        # Use the same JWT secret as Better Auth (should be configured the same)
        payload = jwt.decode(
            token,
            settings.jwt_secret,
            algorithms=[settings.jwt_algorithm]
        )
        return payload
    except jwt.PyJWTError:
        return None

def get_current_user_from_better_auth(
    request: Request,
    credentials: HTTPAuthorizationCredentials = Depends(security),
    session: Session = Depends(get_session)
) -> User:
    """
    Get current user using Better Auth token
    """
    token = credentials.credentials

    # Verify the Better Auth token
    payload = verify_better_auth_token(token)

    if payload is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials from Better Auth",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Better Auth typically stores user ID in 'sub' field
    user_id = payload.get("sub")
    if user_id is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials - no user ID",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Try to find user in our database - this assumes user exists in backend DB
    # This is a challenge since Better Auth manages its own user DB
    try:
        user_uuid = UUID(user_id)
    except ValueError:
        # If it's not a UUID, it might be an email or other identifier
        # Try to find user by email if the payload contains email
        email = payload.get("email")
        if email:
            user = session.exec(select(User).where(User.email == email)).first()
            if user:
                return user

        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid user ID format",
            headers={"WWW-Authenticate": "Bearer"},
        )

    user = session.exec(select(User).where(User.id == user_uuid)).first()
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found in backend database",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return user