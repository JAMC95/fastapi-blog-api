"""Tests for the authentication endpoints."""

from fastapi.testclient import TestClient


class TestLogin:
    def test_login_success(
        self, client: TestClient, user_payload: dict, created_user: dict
    ) -> None:
        response = client.post(
            "/api/v1/auth/login",
            data={
                "username": user_payload["username"],
                "password": user_payload["password"],
            },
        )
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"

    def test_login_wrong_password(
        self, client: TestClient, created_user: dict
    ) -> None:
        response = client.post(
            "/api/v1/auth/login",
            data={"username": "testuser", "password": "wrongpassword"},
        )
        assert response.status_code == 401

    def test_login_nonexistent_user(self, client: TestClient) -> None:
        response = client.post(
            "/api/v1/auth/login",
            data={"username": "nobody", "password": "password"},
        )
        assert response.status_code == 401

    def test_login_missing_fields(self, client: TestClient) -> None:
        response = client.post("/api/v1/auth/login", data={})
        assert response.status_code == 422
