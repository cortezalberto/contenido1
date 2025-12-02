"""Unit tests for AuthService."""

from datetime import datetime, timedelta, timezone
from unittest.mock import MagicMock

import pytest
from jose import jwt

from app.config import settings
from app.domain.services.auth_service import AuthService


class TestAuthService:
    """Test suite for AuthService."""

    @pytest.fixture
    def auth_service(self) -> AuthService:
        """Create AuthService instance with mock repositories."""
        mock_user_repo = MagicMock()
        mock_email_verification_repo = MagicMock()
        mock_refresh_token_repo = MagicMock()
        return AuthService(
            user_repo=mock_user_repo,
            email_verification_repo=mock_email_verification_repo,
            refresh_token_repo=mock_refresh_token_repo,
        )

    def test_hash_password(self, auth_service: AuthService):
        """Test password hashing."""
        password = "TestPassword123!"
        hashed = AuthService.hash_password(password)

        assert hashed != password
        assert hashed.startswith("$2b$")  # bcrypt prefix

    def test_verify_password_correct(self, auth_service: AuthService):
        """Test password verification with correct password."""
        password = "TestPassword123!"
        hashed = AuthService.hash_password(password)

        assert AuthService.verify_password(password, hashed) is True

    def test_verify_password_incorrect(self, auth_service: AuthService):
        """Test password verification with incorrect password."""
        password = "TestPassword123!"
        wrong_password = "WrongPassword123!"
        hashed = AuthService.hash_password(password)

        assert AuthService.verify_password(wrong_password, hashed) is False

    def test_create_access_token(self, auth_service: AuthService):
        """Test access token creation."""
        user_id = "user-123"
        token, expires_at = AuthService.create_access_token(user_id)

        assert token is not None
        assert isinstance(token, str)
        assert len(token) > 0
        assert isinstance(expires_at, datetime)

    def test_create_access_token_payload(self, auth_service: AuthService):
        """Test access token contains correct payload."""
        user_id = "user-123"
        token, _ = AuthService.create_access_token(user_id)

        # Decode and verify payload
        payload = jwt.decode(
            token,
            settings.jwt_secret_key,
            algorithms=[settings.jwt_algorithm],
        )

        assert payload["sub"] == user_id
        assert payload["type"] == "access"
        assert "exp" in payload
        assert "iat" in payload
        assert "jti" in payload

    def test_create_refresh_token(self, auth_service: AuthService):
        """Test refresh token creation."""
        user_id = "user-123"
        token, expires_at, jti = AuthService.create_refresh_token(user_id)

        assert token is not None
        assert isinstance(token, str)
        assert isinstance(expires_at, datetime)
        assert isinstance(jti, str)

    def test_decode_token_valid(self, auth_service: AuthService):
        """Test decoding a valid token."""
        user_id = "user-123"
        token, _ = AuthService.create_access_token(user_id)

        payload = AuthService.decode_token(token)

        assert payload is not None
        assert payload.sub == user_id
        assert payload.type == "access"

    def test_decode_token_invalid(self, auth_service: AuthService):
        """Test decoding an invalid token."""
        payload = AuthService.decode_token("invalid-token")

        assert payload is None

    def test_access_token_expires_correctly(self, auth_service: AuthService):
        """Test that access token expires at expected time."""
        user_id = "user-123"
        token, expires_at = AuthService.create_access_token(user_id)

        # The token should expire approximately at the expected time
        now = datetime.now(timezone.utc)
        expected_delta = timedelta(minutes=settings.jwt_access_token_expire_minutes)

        # Allow 5 seconds margin for test execution
        assert abs((expires_at - now - expected_delta).total_seconds()) < 5

    def test_refresh_token_expires_correctly(self, auth_service: AuthService):
        """Test that refresh token expires at expected time."""
        user_id = "user-123"
        _, expires_at, _ = AuthService.create_refresh_token(user_id)

        # The token should expire approximately at the expected time
        now = datetime.now(timezone.utc)
        expected_delta = timedelta(days=settings.jwt_refresh_token_expire_days)

        # Allow 5 seconds margin for test execution
        assert abs((expires_at - now - expected_delta).total_seconds()) < 5

    def test_tokens_are_unique(self, auth_service: AuthService):
        """Test that generated tokens are unique."""
        user_id = "user-123"
        tokens = [AuthService.create_access_token(user_id)[0] for _ in range(10)]

        assert len(set(tokens)) == 10  # All unique
