from fastapi import Request, HTTPException, status, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from ..utils.security import verify_token
from ..models.user import User
from ..database import get_session
from sqlmodel import Session, select
from uuid import UUID
from typing import Optional
import logging

security = HTTPBearer()

def get_current_user(
    request: Request,
    credentials: HTTPAuthorizationCredentials = Depends(security),
    session: Session = Depends(get_session)
) -> User:
    token = credentials.credentials
    payload = verify_token(token)

    if payload is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )

    user_id = payload.get("sub")
    if user_id is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials - no user ID",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Handle both UUID and email-based user identification
    user = None

    # Try UUID first
    try:
        user_uuid = UUID(user_id)
        user = session.exec(select(User).where(User.id == user_uuid)).first()
    except ValueError:
        # If it's not a UUID, it might be an email
        user = session.exec(select(User).where(User.email == user_id)).first()

        # If still not found, check if payload has email field
        if not user and "email" in payload:
            email = payload.get("email")
            user = session.exec(select(User).where(User.email == email)).first()

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"User not found: {user_id}",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return user

def get_current_user_id(
    request: Request,
    credentials: HTTPAuthorizationCredentials = Depends(security)
) -> UUID:
    token = credentials.credentials
    payload = verify_token(token)

    if payload is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )

    user_id = payload.get("sub")
    if user_id is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials - no user ID",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Handle both UUID and email-based user identification
    try:
        user_uuid = UUID(user_id)
        return user_uuid
    except ValueError:
        # If it's not a UUID, it might be an email - try to find the user first
        from ..database import get_session
        from ..models.user import User
        from sqlmodel import select

        # This is tricky - we need a session to look up the UUID
        # In this case, we'll need to create a temporary session or use dependency injection
        # Let's use the dependency injection approach
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User ID is not in UUID format",
            headers={"WWW-Authenticate": "Bearer"},
        )