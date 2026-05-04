from datetime import datetime

from pydantic import BaseModel, Field

from app.schemas.user import UserPublic


class CommentBase(BaseModel):
    content: str = Field(..., min_length=1, examples=["Great post!"])


class CommentCreate(CommentBase):
    """Schema for creating a new comment."""


class CommentUpdate(BaseModel):
    """Partial update — all fields optional."""

    content: str | None = Field(None, min_length=1)


class CommentResponse(CommentBase):
    """Full comment response including owner info."""

    id: int
    owner_id: int
    post_id: int
    created_at: datetime
    owner: UserPublic

    model_config = {"from_attributes": True}
