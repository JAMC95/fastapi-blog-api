"""CRUD operations for the Post model."""

from sqlalchemy.orm import Session

from app.core.exceptions import ForbiddenException, NotFoundException
from app.models.post import Post
from app.schemas.post import PostCreate, PostUpdate


def get_post(db: Session, post_id: int) -> Post:
    """Return a Post by primary key, raising 404 if not found."""
    post = db.query(Post).filter(Post.id == post_id).first()
    if not post:
        raise NotFoundException("Post", post_id)
    return post


def get_posts(
    db: Session,
    skip: int = 0,
    limit: int = 100,
    published_only: bool = False,
) -> list[Post]:
    query = db.query(Post)
    if published_only:
        query = query.filter(Post.published.is_(True))
    return query.order_by(Post.created_at.desc()).offset(skip).limit(limit).all()


def get_posts_by_user(
    db: Session, user_id: int, skip: int = 0, limit: int = 100
) -> list[Post]:
    return (
        db.query(Post)
        .filter(Post.owner_id == user_id)
        .order_by(Post.created_at.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )


def create_post(db: Session, post_in: PostCreate, owner_id: int) -> Post:
    db_post = Post(**post_in.model_dump(), owner_id=owner_id)
    db.add(db_post)
    db.commit()
    db.refresh(db_post)
    return db_post


def update_post(
    db: Session, post_id: int, post_in: PostUpdate, owner_id: int
) -> Post:
    """Update a post; raises 403 if the caller is not the owner."""
    post = get_post(db, post_id)
    if post.owner_id != owner_id:
        raise ForbiddenException()
    for field, value in post_in.model_dump(exclude_unset=True).items():
        setattr(post, field, value)
    db.commit()
    db.refresh(post)
    return post


def delete_post(db: Session, post_id: int, owner_id: int) -> None:
    """Delete a post; raises 403 if the caller is not the owner."""
    post = get_post(db, post_id)
    if post.owner_id != owner_id:
        raise ForbiddenException()
    db.delete(post)
    db.commit()
