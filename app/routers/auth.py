"""Authentication router — login and JWT token issuance."""

from datetime import timedelta

from fastapi import APIRouter, Depends, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app.config import settings
from app.core.exceptions import CredentialsException
from app.core.security import create_access_token
from app.crud.user import authenticate_user
from app.dependencies import get_db
from app.schemas.token import Token

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post(
    "/login",
    response_model=Token,
    status_code=status.HTTP_200_OK,
    summary="Login",
    response_description="JWT Bearer token",
)
def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db),
) -> Token:
    """Authenticate with **username** and **password** (OAuth2 form data).

    Returns a JWT Bearer token to use in the `Authorization` header.
    """
    user = authenticate_user(db, form_data.username, form_data.password)
    if not user:
        raise CredentialsException()

    access_token = create_access_token(
        data={"sub": user.username},
        expires_delta=timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES),
    )
    return Token(access_token=access_token, token_type="bearer")
