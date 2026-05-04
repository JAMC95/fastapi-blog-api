"""CRUD operations for the Comment model."""

from sqlalchemy.orm import Session

from app.core.exceptions import ForbiddenException, NotFoundException
from app.models.comment import Comment
from app.schemas.comment import CommentCreate, CommentUpdate


def get_comment(db: Session, comment_id: int) -> Comment:
    """Return a Comment by primary key, raising 404 if not found."""
    comment = db.query(Comment).filter(Comment.id == comment_id).first()
    if not comment:
        raise NotFoundException("Comment", comment_id)
    return comment


def get_comments_by_post(
    db: Session, post_id: int, skip: int = 0, limit: int = 100
) -> list[Comment]:
    return (
        db.query(Comment)
        .filter(Comment.post_id == post_id)
        .order_by(Comment.created_at.asc())
        .offset(skip)
        .limit(limit)
        .all()
    )


def create_comment(
    db: Session, comment_in: CommentCreate, owner_id: int, post_id: int
) -> Comment:
    db_comment = Comment(**comment_in.model_dump(), owner_id=owner_id, post_id=post_id)
    db.add(db_comment)
    db.commit()
    db.refresh(db_comment)
    return db_comment


def update_comment(
    db: Session, comment_id: int, comment_in: CommentUpdate, owner_id: int
) -> Comment:
    """Update a comment; raises 403 if the caller is not the owner."""
    comment = get_comment(db, comment_id)
    if comment.owner_id != owner_id:
        raise ForbiddenException()
    for field, value in comment_in.model_dump(exclude_unset=True).items():
        setattr(comment, field, value)
    db.commit()
    db.refresh(comment)
    return comment


def delete_comment(db: Session, comment_id: int, owner_id: int) -> None:
    """Delete a comment; raises 403 if the caller is not the owner."""
    comment = get_comment(db, comment_id)
    if comment.owner_id != owner_id:
        raise ForbiddenException()
    db.delete(comment)
    db.commit()
