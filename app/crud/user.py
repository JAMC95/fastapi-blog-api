"""CRUD operations for the User model."""

from sqlalchemy.orm import Session

from app.core.exceptions import DuplicateException, NotFoundException
from app.core.security import get_password_hash, verify_password
from app.models.user import User
from app.schemas.user import UserCreate, UserUpdate


# ---------------------------------------------------------------------------
# Read helpers
# ---------------------------------------------------------------------------


def get_user(db: Session, user_id: int) -> User:
    """Return a User by primary key, raising 404 if not found."""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise NotFoundException("User", user_id)
    return user


def get_user_by_username(db: Session, username: str) -> User | None:
    return db.query(User).filter(User.username == username).first()


def get_user_by_email(db: Session, email: str) -> User | None:
    return db.query(User).filter(User.email == email).first()


def get_users(db: Session, skip: int = 0, limit: int = 100) -> list[User]:
    return db.query(User).offset(skip).limit(limit).all()


# ---------------------------------------------------------------------------
# Write helpers
# ---------------------------------------------------------------------------


def create_user(db: Session, user_in: UserCreate) -> User:
    """Register a new user, enforcing unique username and email."""
    if get_user_by_username(db, user_in.username):
        raise DuplicateException("User", "username", user_in.username)
    if get_user_by_email(db, user_in.email):
        raise DuplicateException("User", "email", user_in.email)

    db_user = User(
        username=user_in.username,
        email=user_in.email,
        hashed_password=get_password_hash(user_in.password),
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user


def update_user(db: Session, user_id: int, user_in: UserUpdate) -> User:
    """Partially update a user record."""
    user = get_user(db, user_id)
    for field, value in user_in.model_dump(exclude_unset=True).items():
        setattr(user, field, value)
    db.commit()
    db.refresh(user)
    return user


def delete_user(db: Session, user_id: int) -> None:
    """Delete a user and cascade to their posts/comments."""
    user = get_user(db, user_id)
    db.delete(user)
    db.commit()


# ---------------------------------------------------------------------------
# Authentication
# ---------------------------------------------------------------------------


def authenticate_user(db: Session, username: str, password: str) -> User | None:
    """Return the User if credentials are valid, else None."""
    user = get_user_by_username(db, username)
    if not user or not verify_password(password, user.hashed_password):
        return None
    return user
