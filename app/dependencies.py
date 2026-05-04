from collections.abc import Generator

from fastapi import Depends
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError
from sqlalchemy.orm import Session

from app.core.exceptions import CredentialsException
from app.core.security import decode_access_token
from app.database import SessionLocal
from app.models.user import User
from app.schemas.token import TokenData

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")


def get_db() -> Generator[Session, None, None]:
    """Yield a database session and guarantee it is closed afterwards."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db),
) -> User:
    """Decode the JWT token and return the corresponding User."""
    try:
        payload = decode_access_token(token)
        username: str = payload.get("sub", "")
        if not username:
            raise CredentialsException()
        token_data = TokenData(username=username)
    except JWTError as exc:
        raise CredentialsException() from exc

    user = db.query(User).filter(User.username == token_data.username).first()
    if user is None:
        raise CredentialsException()
    return user


def get_current_active_user(
    current_user: User = Depends(get_current_user),
) -> User:
    """Return the current user only if the account is active."""
    if not current_user.is_active:
        raise CredentialsException()
    return current_user
