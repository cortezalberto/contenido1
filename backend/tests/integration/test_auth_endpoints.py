"""Integration tests for authentication endpoints."""

import pytest
from httpx import AsyncClient

from app.infrastructure.database.models.user import User


@pytest.mark.asyncio
class TestAuthEndpoints:
    """Test suite for authentication API endpoints."""

    async def test_register_success(self, client: AsyncClient):
        """Test successful user registration."""
        response = await client.post(
            "/api/v1/auth/register",
            json={
                "email": "newuser@example.com",
                "password": "SecurePass123!",
                "confirm_password": "SecurePass123!",
                "first_name": "New",
                "last_name": "User",
            },
        )

        assert response.status_code == 201
        data = response.json()
        assert data["email"] == "newuser@example.com"
        assert data["first_name"] == "New"
        assert data["last_name"] == "User"
        assert "id" in data
        assert "password_hash" not in data

    async def test_register_duplicate_email(
        self, client: AsyncClient, test_user: User
    ):
        """Test registration with existing email."""
        response = await client.post(
            "/api/v1/auth/register",
            json={
                "email": test_user.email,
                "password": "SecurePass123!",
                "confirm_password": "SecurePass123!",
                "first_name": "Duplicate",
                "last_name": "User",
            },
        )

        assert response.status_code == 409
        assert "already" in response.json()["detail"].lower()

    async def test_register_invalid_email(self, client: AsyncClient):
        """Test registration with invalid email format."""
        response = await client.post(
            "/api/v1/auth/register",
            json={
                "email": "invalid-email",
                "password": "SecurePass123!",
                "confirm_password": "SecurePass123!",
                "first_name": "Test",
                "last_name": "User",
            },
        )

        assert response.status_code == 422

    async def test_register_weak_password(self, client: AsyncClient):
        """Test registration with weak password."""
        response = await client.post(
            "/api/v1/auth/register",
            json={
                "email": "newuser2@example.com",
                "password": "weak",
                "confirm_password": "weak",
                "first_name": "Test",
                "last_name": "User",
            },
        )

        # Weak password should fail validation (422) or business rule (400)
        assert response.status_code in [400, 422]

    async def test_login_success(self, client: AsyncClient, test_user: User):
        """Test successful login."""
        response = await client.post(
            "/api/v1/auth/login",
            json={
                "email": test_user.email,
                "password": "TestPass123!",
            },
        )

        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"
        # Refresh token is in httpOnly cookie, not in response body
        assert "refresh_token" not in data
        # Check for refresh token cookie
        assert "refresh_token" in response.cookies

    async def test_login_wrong_password(self, client: AsyncClient, test_user: User):
        """Test login with wrong password."""
        response = await client.post(
            "/api/v1/auth/login",
            json={
                "email": test_user.email,
                "password": "WrongPassword123!",
            },
        )

        assert response.status_code == 401

    async def test_login_nonexistent_user(self, client: AsyncClient):
        """Test login with non-existent user."""
        response = await client.post(
            "/api/v1/auth/login",
            json={
                "email": "nonexistent@example.com",
                "password": "TestPass123!",
            },
        )

        assert response.status_code == 401

    async def test_refresh_token_success(self, client: AsyncClient, test_user: User):
        """Test successful token refresh."""
        # First login to get tokens
        login_response = await client.post(
            "/api/v1/auth/login",
            json={
                "email": test_user.email,
                "password": "TestPass123!",
            },
        )

        # Get refresh token from cookie
        refresh_token = login_response.cookies.get("refresh_token")
        assert refresh_token is not None

        # Now refresh using the cookie
        response = await client.post(
            "/api/v1/auth/refresh",
            cookies={"refresh_token": refresh_token},
        )

        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        # New refresh token should be in cookie
        assert "refresh_token" in response.cookies

    async def test_refresh_token_invalid(self, client: AsyncClient):
        """Test token refresh with invalid token."""
        response = await client.post(
            "/api/v1/auth/refresh",
            cookies={"refresh_token": "invalid-token"},
        )

        assert response.status_code == 401

    async def test_refresh_token_missing(self, client: AsyncClient):
        """Test token refresh without token."""
        response = await client.post("/api/v1/auth/refresh")

        assert response.status_code == 401

    async def test_logout_success(
        self, client: AsyncClient, test_user: User, auth_headers: dict
    ):
        """Test successful logout."""
        # First login to get refresh token cookie
        login_response = await client.post(
            "/api/v1/auth/login",
            json={
                "email": test_user.email,
                "password": "TestPass123!",
            },
        )
        refresh_token = login_response.cookies.get("refresh_token")

        response = await client.post(
            "/api/v1/auth/logout",
            headers=auth_headers,
            cookies={"refresh_token": refresh_token} if refresh_token else {},
        )

        assert response.status_code == 200
        assert response.json()["message"] == "Logged out successfully"

    async def test_logout_without_auth(self, client: AsyncClient):
        """Test logout without authentication still returns success."""
        # Logout endpoint doesn't require authentication - it just clears cookies
        response = await client.post("/api/v1/auth/logout")

        assert response.status_code == 200

    async def test_get_current_user(
        self, client: AsyncClient, test_user: User, auth_headers: dict
    ):
        """Test getting current user info."""
        response = await client.get(
            "/api/v1/auth/me",
            headers=auth_headers,
        )

        assert response.status_code == 200
        data = response.json()
        assert data["email"] == test_user.email
        assert data["first_name"] == test_user.first_name
        assert data["last_name"] == test_user.last_name

    async def test_get_current_user_unauthenticated(self, client: AsyncClient):
        """Test getting current user without authentication."""
        response = await client.get("/api/v1/auth/me")

        # Should be 401 Unauthorized or 403 Forbidden
        assert response.status_code in [401, 403]
