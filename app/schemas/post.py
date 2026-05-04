from datetime import datetime

from pydantic import BaseModel, Field

from app.schemas.user import UserPublic


class PostBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=255, examples=["My first post"])
    content: str = Field(..., min_length=1, examples=["Hello, world!"])
    published: bool = Field(True, examples=[True])


class PostCreate(PostBase):
    """Schema for creating a new post."""


class PostUpdate(BaseModel):
    """Partial update — all fields optional."""

    title: str | None = Field(None, min_length=1, max_length=255)
    content: str | None = None
    published: bool | None = None


class PostResponse(PostBase):
    """Full post response including owner info."""

    id: int
    owner_id: int
    created_at: datetime
    owner: UserPublic

    model_config = {"from_attributes": True}
