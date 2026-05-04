"""Comments router — nested under posts (`/posts/{post_id}/comments/`)."""

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.crud import comment as comment_crud
from app.crud import post as post_crud
from app.dependencies import get_current_active_user, get_db
from app.models.comment import Comment
from app.models.user import User
from app.schemas.comment import CommentCreate, CommentResponse, CommentUpdate

router = APIRouter(prefix="/posts/{post_id}/comments", tags=["Comments"])


@router.post(
    "/",
    response_model=CommentResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a comment",
)
def create_comment(
    post_id: int,
    comment_in: CommentCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> Comment:
    """Add a comment to a post. Post must exist (404 otherwise)."""
    post_crud.get_post(db, post_id)  # validates post exists
    return comment_crud.create_comment(
        db, comment_in, owner_id=current_user.id, post_id=post_id
    )


@router.get(
    "/",
    response_model=list[CommentResponse],
    status_code=status.HTTP_200_OK,
    summary="List comments for a post",
)
def list_comments(
    post_id: int,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
) -> list[Comment]:
    """Return all comments for a given post. No authentication required."""
    post_crud.get_post(db, post_id)  # validates post exists
    return comment_crud.get_comments_by_post(db, post_id, skip=skip, limit=limit)


@router.put(
    "/{comment_id}",
    response_model=CommentResponse,
    status_code=status.HTTP_200_OK,
    summary="Update a comment",
)
def update_comment(
    post_id: int,  # noqa: ARG001 — kept for URL consistency
    comment_id: int,
    comment_in: CommentUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> Comment:
    """Update a comment. Only the comment owner may do this (403 otherwise)."""
    return comment_crud.update_comment(
        db, comment_id, comment_in, owner_id=current_user.id
    )


@router.delete(
    "/{comment_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a comment",
)
def delete_comment(
    post_id: int,  # noqa: ARG001 — kept for URL consistency
    comment_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> None:
    """Delete a comment. Only the comment owner may do this (403 otherwise)."""
    comment_crud.delete_comment(db, comment_id, owner_id=current_user.id)
