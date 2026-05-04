"""Users router — registration and account management."""

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.exceptions import ForbiddenException
from app.crud import user as user_crud
from app.dependencies import get_current_active_user, get_db
from app.models.user import User
from app.schemas.user import UserCreate, UserResponse, UserUpdate

router = APIRouter(prefix="/users", tags=["Users"])


@router.post(
    "/",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Register a new user",
)
def create_user(user_in: UserCreate, db: Session = Depends(get_db)) -> User:
    """Create a new user account. No authentication required."""
    return user_crud.create_user(db, user_in)


@router.get(
    "/",
    response_model=list[UserResponse],
    status_code=status.HTTP_200_OK,
    summary="List users",
)
def list_users(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_active_user),
) -> list[User]:
    """Return a paginated list of all users. Requires authentication."""
    return user_crud.get_users(db, skip=skip, limit=limit)


@router.get(
    "/me",
    response_model=UserResponse,
    status_code=status.HTTP_200_OK,
    summary="Get current user",
)
def get_me(current_user: User = Depends(get_current_active_user)) -> User:
    """Return the profile of the currently authenticated user."""
    return current_user


@router.get(
    "/{user_id}",
    response_model=UserResponse,
    status_code=status.HTTP_200_OK,
    summary="Get user by ID",
)
def get_user(
    user_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_active_user),
) -> User:
    """Fetch a single user by their ID. Requires authentication."""
    return user_crud.get_user(db, user_id)


@router.put(
    "/{user_id}",
    response_model=UserResponse,
    status_code=status.HTTP_200_OK,
    summary="Update user",
)
def update_user(
    user_id: int,
    user_in: UserUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> User:
    """Update a user account.

    Only the account owner or a superuser may update the record.
    """
    if current_user.id != user_id and not current_user.is_superuser:
        raise ForbiddenException()
    return user_crud.update_user(db, user_id, user_in)


@router.delete(
    "/{user_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete user",
)
def delete_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> None:
    """Delete a user account.

    Only the account owner or a superuser may delete the record.
    """
    if current_user.id != user_id and not current_user.is_superuser:
        raise ForbiddenException()
    user_crud.delete_user(db, user_id)
