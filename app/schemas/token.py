from pydantic import BaseModel


class Token(BaseModel):
    """JWT access token returned after successful login."""

    access_token: str
    token_type: str


class TokenData(BaseModel):
    """Payload extracted from a decoded JWT."""

    username: str | None = None
