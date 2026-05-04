"""Posts router — full CRUD for blog posts."""

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.crud import post as post_crud
from app.dependencies import get_current_active_user, get_db
from app.models.post import Post
from app.models.user import User
from app.schemas.post import PostCreate, PostResponse, PostUpdate

router = APIRouter(prefix="/posts", tags=["Posts"])


@router.post(
    "/",
    response_model=PostResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a post",
)
def create_post(
    post_in: PostCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> Post:
    """Create a new blog post owned by the authenticated user."""
    return post_crud.create_post(db, post_in, owner_id=current_user.id)


@router.get(
    "/",
    response_model=list[PostResponse],
    status_code=status.HTTP_200_OK,
    summary="List posts",
)
def list_posts(
    skip: int = 0,
    limit: int = 100,
    published_only: bool = False,
    db: Session = Depends(get_db),
) -> list[Post]:
    """Return a paginated list of posts. No authentication required.

    Use `published_only=true` to filter only published posts.
    """
    return post_crud.get_posts(db, skip=skip, limit=limit, published_only=published_only)


@router.get(
    "/{post_id}",
    response_model=PostResponse,
    status_code=status.HTTP_200_OK,
    summary="Get post by ID",
)
def get_post(post_id: int, db: Session = Depends(get_db)) -> Post:
    """Fetch a single post by its ID. No authentication required."""
    return post_crud.get_post(db, post_id)


@router.put(
    "/{post_id}",
    response_model=PostResponse,
    status_code=status.HTTP_200_OK,
    summary="Update post",
)
def update_post(
    post_id: int,
    post_in: PostUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> Post:
    """Update a post. Only the post owner may update it (403 otherwise)."""
    return post_crud.update_post(db, post_id, post_in, owner_id=current_user.id)


@router.delete(
    "/{post_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete post",
)
def delete_post(
    post_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> None:
    """Delete a post. Only the post owner may delete it (403 otherwise)."""
    post_crud.delete_post(db, post_id, owner_id=current_user.id)
