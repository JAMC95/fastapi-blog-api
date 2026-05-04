"""Tests for the posts endpoints."""

import pytest
from fastapi.testclient import TestClient


class TestCreatePost:
    def test_create_success(
        self, client: TestClient, auth_headers: dict, post_payload: dict
    ) -> None:
        response = client.post("/api/v1/posts/", json=post_payload, headers=auth_headers)
        assert response.status_code == 201
        data = response.json()
        assert data["title"] == post_payload["title"]
        assert data["content"] == post_payload["content"]
        assert "owner" in data
        assert data["owner"]["username"] == "testuser"

    def test_create_requires_auth(
        self, client: TestClient, post_payload: dict
    ) -> None:
        response = client.post("/api/v1/posts/", json=post_payload)
        assert response.status_code == 401

    def test_create_empty_title_rejected(
        self, client: TestClient, auth_headers: dict
    ) -> None:
        response = client.post(
            "/api/v1/posts/",
            json={"title": "", "content": "Some content"},
            headers=auth_headers,
        )
        assert response.status_code == 422


class TestListPosts:
    def test_list_all_posts_public(
        self, client: TestClient, created_post: dict
    ) -> None:
        response = client.get("/api/v1/posts/")
        assert response.status_code == 200
        assert isinstance(response.json(), list)
        assert len(response.json()) >= 1

    def test_list_published_only(
        self, client: TestClient, auth_headers: dict
    ) -> None:
        # Create a draft post
        client.post(
            "/api/v1/posts/",
            json={"title": "Draft", "content": "...", "published": False},
            headers=auth_headers,
        )
        # Create a published post
        client.post(
            "/api/v1/posts/",
            json={"title": "Published", "content": "...", "published": True},
            headers=auth_headers,
        )
        response = client.get("/api/v1/posts/?published_only=true")
        assert response.status_code == 200
        posts = response.json()
        assert all(p["published"] for p in posts)

    def test_pagination(self, client: TestClient, auth_headers: dict) -> None:
        for i in range(5):
            client.post(
                "/api/v1/posts/",
                json={"title": f"Post {i}", "content": "content"},
                headers=auth_headers,
            )
        response = client.get("/api/v1/posts/?skip=0&limit=3")
        assert response.status_code == 200
        assert len(response.json()) == 3


class TestGetPost:
    def test_get_existing_post(
        self, client: TestClient, created_post: dict
    ) -> None:
        response = client.get(f"/api/v1/posts/{created_post['id']}")
        assert response.status_code == 200
        assert response.json()["id"] == created_post["id"]

    def test_get_nonexistent_post(self, client: TestClient) -> None:
        response = client.get("/api/v1/posts/99999")
        assert response.status_code == 404


class TestUpdatePost:
    def test_update_own_post(
        self, client: TestClient, auth_headers: dict, created_post: dict
    ) -> None:
        response = client.put(
            f"/api/v1/posts/{created_post['id']}",
            json={"title": "Updated Title"},
            headers=auth_headers,
        )
        assert response.status_code == 200
        assert response.json()["title"] == "Updated Title"
        # Other fields unchanged
        assert response.json()["content"] == created_post["content"]

    def test_update_other_user_post_forbidden(
        self,
        client: TestClient,
        auth_headers: dict,
        created_post: dict,
        second_user_payload: dict,
    ) -> None:
        # Register and login as second user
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
            f"/api/v1/posts/{created_post['id']}",
            json={"title": "Hijacked"},
            headers=other_headers,
        )
        assert response.status_code == 403


class TestDeletePost:
    def test_delete_own_post(
        self, client: TestClient, auth_headers: dict, created_post: dict
    ) -> None:
        response = client.delete(
            f"/api/v1/posts/{created_post['id']}", headers=auth_headers
        )
        assert response.status_code == 204
        # Verify it's gone
        assert client.get(f"/api/v1/posts/{created_post['id']}").status_code == 404

    def test_delete_requires_auth(
        self, client: TestClient, created_post: dict
    ) -> None:
        response = client.delete(f"/api/v1/posts/{created_post['id']}")
        assert response.status_code == 401
