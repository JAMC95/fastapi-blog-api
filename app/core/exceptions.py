"""Custom HTTPException subclasses with pre-filled status codes and messages.

Raising these in route handlers or CRUD functions provides consistent error
responses throughout the API without repeating boiler-plate in every handler.
"""

from fastapi import HTTPException, status


class CredentialsException(HTTPException):
    """401 — invalid or missing authentication credentials."""

    def __init__(self) -> None:
        super().__init__(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials.",
            headers={"WWW-Authenticate": "Bearer"},
        )


class NotFoundException(HTTPException):
    """404 — a requested resource does not exist."""

    def __init__(self, resource: str, resource_id: int) -> None:
        super().__init__(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"{resource} with id {resource_id} not found.",
        )


class ForbiddenException(HTTPException):
    """403 — the authenticated user lacks permission for this action."""

    def __init__(self) -> None:
        super().__init__(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have permission to perform this action.",
        )


class DuplicateException(HTTPException):
    """409 — a resource with the same unique field already exists."""

    def __init__(self, resource: str, field: str, value: str) -> None:
        super().__init__(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"{resource} with {field} '{value}' already exists.",
        )
