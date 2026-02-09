from fastapi import APIRouter, Depends, HTTPException, status, Request
from slowapi import Limiter
from slowapi.util import get_remote_address
from sqlmodel import Session
from datetime import timedelta
from ..database import get_session
from ..models.user import UserCreate
from ..schemas.user import UserLogin, Token
from ..services.auth_service import AuthService
from ..utils.security import create_access_token
from ..config import settings
from ..middleware.auth import get_current_user
from typing import Dict


# Initialize limiter for this router
limiter = Limiter(key_func=get_remote_address)

router = APIRouter(prefix="/api/auth", tags=["auth"])

@router.post("/sign-up", response_model=Token)
@limiter.limit("5/minute")  # Limit registration attempts
def sign_up(request: Request, user_create: UserCreate, session: Session = Depends(get_session)):
    """
    Register a new user and return JWT token
    """
    auth_service = AuthService(session)

    try:
        user = auth_service.register_user(user_create)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

    # Create access token
    access_token_expires = timedelta(hours=settings.jwt_expiration_hours)
    access_token = create_access_token(
        data={"sub": str(user.id)}, expires_delta=access_token_expires
    )

    return {"access_token": access_token, "token_type": "bearer"}


@router.post("/sign-in", response_model=Token)
@limiter.limit("10/minute")  # Limit login attempts
def sign_in(request: Request, user_login: UserLogin, session: Session = Depends(get_session)):
    """
    Authenticate user and return JWT token
    """
    auth_service = AuthService(session)

    user = auth_service.authenticate_user(user_login.email, user_login.password)

    if not user:
        # Add a slight delay to prevent timing attacks
        import time
        time.sleep(0.5)

        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Create access token
    access_token_expires = timedelta(hours=settings.jwt_expiration_hours)
    access_token = create_access_token(
        data={"sub": str(user.id)}, expires_delta=access_token_expires
    )

    return {"access_token": access_token, "token_type": "bearer"}


@router.post("/sign-out")
def sign_out():
    """
    Sign out user (client should clear token)
    """
    # For JWT tokens, the client-side token should be cleared
    # This endpoint can return a success response to confirm sign-out
    return {"message": "Successfully signed out"}


@router.get("/me")
def get_current_user_profile(
    current_user: Dict = Depends(get_current_user)
):
    """
    Get current user profile information
    """
    return {
        "id": current_user.id,
        "email": current_user.email,
        "created_at": current_user.created_at,
        "updated_at": current_user.updated_at
    }