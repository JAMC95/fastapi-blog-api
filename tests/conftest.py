"""
pytest fixtures shared across all test modules.

An in-memory SQLite database is rebuilt for every test function, guaranteeing
full isolation without the overhead of a file-based DB.
"""

from collections.abc import Generator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base
from app.dependencies import get_db
from app.main import app

# ---------------------------------------------------------------------------
# In-memory database — created fresh for each test
# ---------------------------------------------------------------------------

_TEST_DATABASE_URL = "sqlite:///:memory:"

_engine = create_engine(
    _TEST_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,  # single shared connection → tables persist per-test
)
_TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=_engine)


@pytest.fixture()
def db_session() -> Generator[Session, None, None]:
    """Create all tables, yield a session, then drop everything."""
    Base.metadata.create_all(bind=_engine)
    session = _TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=_engine)


@pytest.fixture()
def client(db_session: Session) -> Generator[TestClient, None, None]:
    """TestClient wired to the in-memory database session."""

    def _override_get_db() -> Generator[Session, None, None]:
        yield db_session

    app.dependency_overrides[get_db] = _override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


# ---------------------------------------------------------------------------
# Reusable data payloads
# ---------------------------------------------------------------------------


@pytest.fixture()
def user_payload() -> dict[str, str]:
    return {
        "username": "testuser",
        "email": "test@example.com",
        "password": "testpassword123",
    }


@pytest.fixture()
def second_user_payload() -> dict[str, str]:
    return {
        "username": "otheruser",
        "email": "other@example.com",
        "password": "otherpassword123",
    }


@pytest.fixture()
def created_user(client: TestClient, user_payload: dict[str, str]) -> dict:
    response = client.post("/api/v1/users/", json=user_payload)
    assert response.status_code == 201
    return response.json()


@pytest.fixture()
def auth_headers(
    client: TestClient,
    user_payload: dict[str, str],
    created_user: dict,
) -> dict[str, str]:
    """Return Authorization headers for the primary test user."""
    response = client.post(
        "/api/v1/auth/login",
        data={
            "username": user_payload["username"],
            "password": user_payload["password"],
        },
    )
    assert response.status_code == 200
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture()
def post_payload() -> dict:
    return {"title": "Test Post", "content": "Test content here.", "published": True}


@pytest.fixture()
def created_post(client: TestClient, auth_headers: dict, post_payload: dict) -> dict:
    response = client.post("/api/v1/posts/", json=post_payload, headers=auth_headers)
    assert response.status_code == 201
    return response.json()
