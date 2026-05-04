"""Tests for the comments endpoints (nested under posts)."""

import pytest
from fastapi.testclient import TestClient


@pytest.fixture()
def comment_payload() -> dict[str, str]:
    return {"content": "This is a great post!"}


@pytest.fixture()
def created_comment(
    client: TestClient,
    auth_headers: dict,
    created_post: dict,
    comment_payload: dict,
) -> dict:
    url = f"/api/v1/posts/{created_post['id']}/comments/"
    response = client.post(url, json=comment_payload, headers=auth_headers)
    assert response.status_code == 201
    return response.json()


class TestCreateComment:
    def test_create_success(
        self,
        client: TestClient,
        auth_headers: dict,
        created_post: dict,
        comment_payload: dict,
    ) -> None:
        response = client.post(
            f"/api/v1/posts/{created_post['id']}/comments/",
            json=comment_payload,
            headers=auth_headers,
        )
        assert response.status_code == 201
        data = response.json()
        assert data["content"] == comment_payload["content"]
        assert data["post_id"] == created_post["id"]
        assert "owner" in data

    def test_create_requires_auth(
        self, client: TestClient, created_post: dict, comment_payload: dict
    ) -> None:
        response = client.post(
            f"/api/v1/posts/{created_post['id']}/comments/", json=comment_payload
        )
        assert response.status_code == 401

    def test_create_on_nonexistent_post(
        self, client: TestClient, auth_headers: dict, comment_payload: dict
    ) -> None:
        response = client.post(
            "/api/v1/posts/99999/comments/",
            json=comment_payload,
            headers=auth_headers,
        )
        assert response.status_code == 404


class TestListComments:
    def test_list_comments_public(
        self, client: TestClient, created_post: dict, created_comment: dict
    ) -> None:
        response = client.get(f"/api/v1/posts/{created_post['id']}/comments/")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) >= 1

    def test_list_comments_nonexistent_post(self, client: TestClient) -> None:
        response = client.get("/api/v1/posts/99999/comments/")
        assert response.status_code == 404


class TestUpdateComment:
    def test_update_own_comment(
        self,
        client: TestClient,
        auth_headers: dict,
        created_post: dict,
        created_comment: dict,
    ) -> None:
        response = client.put(
            f"/api/v1/posts/{created_post['id']}/comments/{created_comment['id']}",
            json={"content": "Edited comment"},
            headers=auth_headers,
        )
        assert response.status_code == 200
        assert response.json()["content"] == "Edited comment"

    def test_update_other_user_comment_forbidden(
        self,
        client: TestClient,
        created_post: dict,
        created_comment: dict,
        second_user_payload: dict,
    ) -> None:
        client.post("/api/v1/users/", json=second_user_payload)
        token_resp = client.post(
            "/api/v1/auth/login",
            data={
                "username": second_user_payload["username"],
                "password": second_user_payload["password"],
            },
        )
        other_headers = {"Authorization": f"Bearer {token_resp.json()['access_token']}"}
        response = client.put(
            f"/api/v1/posts/{created_post['id']}/comments/{created_comment['id']}",
            json={"content": "Hijacked!"},
            headers=other_headers,
        )
        assert response.status_code == 403


class TestDeleteComment:
    def test_delete_own_comment(
        self,
        client: TestClient,
        auth_headers: dict,
        created_post: dict,
        created_comment: dict,
    ) -> None:
        response = client.delete(
            f"/api/v1/posts/{created_post['id']}/comments/{created_comment['id']}",
            headers=auth_headers,
        )
        assert response.status_code == 204

    def test_delete_requires_auth(
        self, client: TestClient, created_post: dict, created_comment: dict
    ) -> None:
        response = client.delete(
            f"/api/v1/posts/{created_post['id']}/comments/{created_comment['id']}"
        )
        assert response.status_code == 401
