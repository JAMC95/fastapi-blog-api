from datetime import datetime

from pydantic import BaseModel, EmailStr, Field


class UserBase(BaseModel):
    username: str = Field(..., min_length=3, max_length=50, examples=["alice"])
    email: EmailStr = Field(..., examples=["alice@example.com"])


class UserCreate(UserBase):
    """Schema for registering a new user."""

    password: str = Field(..., min_length=8, examples=["secret123"])


class UserUpdate(BaseModel):
    """All fields are optional — send only what needs changing."""

    username: str | None = Field(None, min_length=3, max_length=50)
    email: EmailStr | None = None
    is_active: bool | None = None


class UserPublic(BaseModel):
    """Minimal user info embedded in other responses (e.g. post owner)."""

    id: int
    username: str
    email: str

    model_config = {"from_attributes": True}


class UserResponse(UserBase):
    """Full user response — never exposes hashed_password."""

    id: int
    is_active: bool
    is_superuser: bool
    created_at: datetime

    model_config = {"from_attributes": True}
