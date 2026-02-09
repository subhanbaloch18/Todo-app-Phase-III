from sqlmodel import Session, select
from ..models.user import User, UserCreate
from ..utils.security import get_password_hash, verify_password
from typing import Optional
from uuid import UUID

class AuthService:
    def __init__(self, session: Session):
        self.session = session

    def register_user(self, user_create: UserCreate) -> User:
        # Check if user already exists
        existing_user = self.session.exec(
            select(User).where(User.email == user_create.email)
        ).first()

        if existing_user:
            raise ValueError("User with this email already exists")

        # Create new user
        hashed_password = get_password_hash(user_create.password)
        db_user = User(
            email=user_create.email,
            password_hash=hashed_password
        )

        self.session.add(db_user)
        self.session.commit()
        self.session.refresh(db_user)

        return db_user

    def authenticate_user(self, email: str, password: str) -> Optional[User]:
        user = self.session.exec(
            select(User).where(User.email == email)
        ).first()

        if not user or not verify_password(password, user.password_hash):
            return None

        return user

    def get_user_by_email(self, email: str) -> Optional[User]:
        user = self.session.exec(
            select(User).where(User.email == email)
        ).first()

        return user

    def get_user_by_id(self, user_id: UUID) -> Optional[User]:
        user = self.session.exec(
            select(User).where(User.id == user_id)
        ).first()

        return user