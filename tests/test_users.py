"""Tests for the users endpoints."""

from fastapi.testclient import TestClient


class TestCreateUser:
    def test_register_success(self, client: TestClient, user_payload: dict) -> None:
        response = client.post("/api/v1/users/", json=user_payload)
        assert response.status_code == 201
        data = response.json()
        assert data["username"] == user_payload["username"]
        assert data["email"] == user_payload["email"]
        # Password must never appear in the response
        assert "password" not in data
        assert "hashed_password" not in data

    def test_register_duplicate_username(
        self, client: TestClient, user_payload: dict, created_user: dict
    ) -> None:
        response = client.post("/api/v1/users/", json=user_payload)
        assert response.status_code == 409

    def test_register_duplicate_email(
        self, client: TestClient, user_payload: dict, created_user: dict
    ) -> None:
        payload = {**user_payload, "username": "differentuser"}
        response = client.post("/api/v1/users/", json=payload)
        assert response.status_code == 409

    def test_register_invalid_email(self, client: TestClient) -> None:
        response = client.post(
            "/api/v1/users/",
            json={"username": "alice", "email": "not-an-email", "password": "secret123"},
        )
        assert response.status_code == 422

    def test_register_short_password(self, client: TestClient) -> None:
        response = client.post(
            "/api/v1/users/",
            json={"username": "alice", "email": "alice@example.com", "password": "short"},
        )
        assert response.status_code == 422


class TestGetUsers:
    def test_list_users_requires_auth(self, client: TestClient) -> None:
        response = client.get("/api/v1/users/")
        assert response.status_code == 401

    def test_list_users(
        self, client: TestClient, auth_headers: dict, created_user: dict
    ) -> None:
        response = client.get("/api/v1/users/", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) >= 1

    def test_get_me(
        self, client: TestClient, auth_headers: dict, created_user: dict
    ) -> None:
        response = client.get("/api/v1/users/me", headers=auth_headers)
        assert response.status_code == 200
        assert response.json()["username"] == "testuser"

    def test_get_user_by_id(
        self, client: TestClient, auth_headers: dict, created_user: dict
    ) -> None:
        response = client.get(
            f"/api/v1/users/{created_user['id']}", headers=auth_headers
        )
        assert response.status_code == 200
        assert response.json()["id"] == created_user["id"]

    def test_get_nonexistent_user(
        self, client: TestClient, auth_headers: dict
    ) -> None:
        response = client.get("/api/v1/users/99999", headers=auth_headers)
        assert response.status_code == 404


class TestUpdateUser:
    def test_update_own_username(
        self, client: TestClient, auth_headers: dict, created_user: dict
    ) -> None:
        response = client.put(
            f"/api/v1/users/{created_user['id']}",
            json={"username": "updated_user"},
            headers=auth_headers,
        )
        assert response.status_code == 200
        assert response.json()["username"] == "updated_user"

    def test_update_other_user_forbidden(
        self,
        client: TestClient,
        auth_headers: dict,
        second_user_payload: dict,
    ) -> None:
        # Create a second user
        resp = client.post("/api/v1/users/", json=second_user_payload)
        second_id = resp.json()["id"]

        response = client.put(
            f"/api/v1/users/{second_id}",
            json={"username": "hacker"},
            headers=auth_headers,
        )
        assert response.status_code == 403


class TestDeleteUser:
    def test_delete_own_account(
        self, client: TestClient, auth_headers: dict, created_user: dict
    ) -> None:
        response = client.delete(
            f"/api/v1/users/{created_user['id']}", headers=auth_headers
        )
        assert response.status_code == 204

    def test_delete_other_user_forbidden(
        self,
        client: TestClient,
        auth_headers: dict,
        second_user_payload: dict,
    ) -> None:
        resp = client.post("/api/v1/users/", json=second_user_payload)
        second_id = resp.json()["id"]
        response = client.delete(f"/api/v1/users/{second_id}", headers=auth_headers)
        assert response.status_code == 403
