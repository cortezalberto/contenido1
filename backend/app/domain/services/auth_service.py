"""Authentication Service."""

import hashlib
import secrets
from datetime import datetime, timedelta, timezone
from uuid import uuid4

from jose import jwt
from passlib.context import CryptContext

from app.config import settings
from app.domain.entities.user import UserRole
from app.infrastructure.database.models.user import User
from app.infrastructure.repositories.user_repository import (
    EmailVerificationRepository,
    PasswordResetTokenRepository,
    RefreshTokenRepository,
    UserRepository,
)
from app.schemas.auth import LoginResponse, RefreshResponse, TokenPayload, UserBasicResponse

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


class AuthService:
    """Service for authentication operations."""

    def __init__(
        self,
        user_repo: UserRepository,
        email_verification_repo: EmailVerificationRepository,
        refresh_token_repo: RefreshTokenRepository,
        password_reset_repo: PasswordResetTokenRepository | None = None,
    ) -> None:
        self.user_repo = user_repo
        self.email_verification_repo = email_verification_repo
        self.refresh_token_repo = refresh_token_repo
        self.password_reset_repo = password_reset_repo

    # =========================================================================
    # PASSWORD HASHING
    # =========================================================================

    @staticmethod
    def hash_password(password: str) -> str:
        """Hash a password using bcrypt."""
        return pwd_context.hash(password)

    @staticmethod
    def verify_password(plain_password: str, hashed_password: str) -> bool:
        """Verify a password against its hash."""
        return pwd_context.verify(plain_password, hashed_password)

    @staticmethod
    def hash_token(token: str) -> str:
        """Hash a token using SHA-256."""
        return hashlib.sha256(token.encode()).hexdigest()

    # =========================================================================
    # JWT TOKEN GENERATION
    # =========================================================================

    @staticmethod
    def create_access_token(user_id: str) -> tuple[str, datetime]:
        """Create a new access token."""
        now = datetime.now(timezone.utc)
        expires = now + timedelta(minutes=settings.jwt_access_token_expire_minutes)
        jti = str(uuid4())

        payload = {
            "sub": user_id,
            "type": "access",
            "exp": expires,
            "iat": now,
            "jti": jti,
        }

        token = jwt.encode(
            payload,
            settings.jwt_secret_key,
            algorithm=settings.jwt_algorithm,
        )
        return token, expires

    @staticmethod
    def create_refresh_token(user_id: str) -> tuple[str, datetime, str]:
        """Create a new refresh token. Returns (token, expires_at, jti)."""
        now = datetime.now(timezone.utc)
        expires = now + timedelta(days=settings.jwt_refresh_token_expire_days)
        jti = str(uuid4())

        payload = {
            "sub": user_id,
            "type": "refresh",
            "exp": expires,
            "iat": now,
            "jti": jti,
        }

        token = jwt.encode(
            payload,
            settings.jwt_secret_key,
            algorithm=settings.jwt_algorithm,
        )
        return token, expires, jti

    @staticmethod
    def decode_token(token: str) -> TokenPayload | None:
        """Decode and validate a JWT token."""
        try:
            payload = jwt.decode(
                token,
                settings.jwt_secret_key,
                algorithms=[settings.jwt_algorithm],
            )
            return TokenPayload(
                sub=payload["sub"],
                type=payload["type"],
                exp=datetime.fromtimestamp(payload["exp"], tz=timezone.utc),
                iat=datetime.fromtimestamp(payload["iat"], tz=timezone.utc),
                jti=payload["jti"],
            )
        except Exception:
            return None

    # =========================================================================
    # USER REGISTRATION
    # =========================================================================

    async def register_user(
        self,
        email: str,
        password: str,
        first_name: str,
        last_name: str,
    ) -> tuple[User, str]:
        """
        Register a new user.
        Returns (user, verification_token).
        """
        # Check if email exists
        if await self.user_repo.email_exists(email):
            raise ValueError("Email already registered")

        # Create user
        password_hash = self.hash_password(password)
        user = await self.user_repo.create({
            "email": email.lower(),
            "password_hash": password_hash,
            "first_name": first_name,
            "last_name": last_name,
            "role": UserRole.PENDING,
            "is_active": True,
            "is_verified": False,
        })

        # Create verification token
        verification_token = secrets.token_urlsafe(32)
        token_hash = self.hash_token(verification_token)
        expires_at = datetime.now(timezone.utc) + timedelta(hours=24)

        await self.email_verification_repo.create_verification(
            user_id=user.id,
            token_hash=token_hash,
            expires_at=expires_at,
        )

        return user, verification_token

    # =========================================================================
    # USER LOGIN
    # =========================================================================

    async def authenticate_user(
        self,
        email: str,
        password: str,
        user_agent: str | None = None,
        ip_address: str | None = None,
    ) -> LoginResponse:
        """Authenticate user and return tokens."""
        # Get user
        user = await self.user_repo.get_by_email(email)
        if not user:
            raise ValueError("Invalid credentials")

        # Verify password
        if not self.verify_password(password, user.password_hash):
            raise ValueError("Invalid credentials")

        # Check if active
        if not user.is_active:
            raise ValueError("Account is inactive")

        # Check if verified
        if not user.is_verified:
            raise ValueError("Email not verified")

        # Create tokens
        access_token, _ = self.create_access_token(user.id)
        refresh_token, refresh_expires, _ = self.create_refresh_token(user.id)

        # Store refresh token
        token_hash = self.hash_token(refresh_token)
        await self.refresh_token_repo.create_token(
            user_id=user.id,
            token_hash=token_hash,
            expires_at=refresh_expires,
            user_agent=user_agent,
            ip_address=ip_address,
        )

        # Update last login
        await self.user_repo.update_last_login(user)

        return LoginResponse(
            access_token=access_token,
            refresh_token=refresh_token,
            expires_in=settings.jwt_access_token_expire_minutes * 60,
            user=UserBasicResponse(
                id=user.id,
                email=user.email,
                first_name=user.first_name,
                last_name=user.last_name,
                role=user.role,
                is_active=user.is_active,
                is_verified=user.is_verified,
            ),
        )

    # =========================================================================
    # TOKEN REFRESH
    # =========================================================================

    async def refresh_tokens(
        self,
        refresh_token: str,
        user_agent: str | None = None,
        ip_address: str | None = None,
    ) -> RefreshResponse:
        """Refresh access token using refresh token."""
        # Decode token
        payload = self.decode_token(refresh_token)
        if not payload or payload.type != "refresh":
            raise ValueError("Invalid refresh token")

        # Verify token in database
        token_hash = self.hash_token(refresh_token)
        stored_token = await self.refresh_token_repo.get_valid_token(token_hash)
        if not stored_token:
            raise ValueError("Invalid or expired refresh token")

        # Get user
        user = await self.user_repo.get_by_id(payload.sub)
        if not user or not user.is_active:
            raise ValueError("User not found or inactive")

        # Revoke old refresh token (rotation)
        await self.refresh_token_repo.revoke_token(stored_token)

        # Create new tokens
        access_token, _ = self.create_access_token(user.id)
        new_refresh_token, refresh_expires, _ = self.create_refresh_token(user.id)

        # Store new refresh token
        new_token_hash = self.hash_token(new_refresh_token)
        await self.refresh_token_repo.create_token(
            user_id=user.id,
            token_hash=new_token_hash,
            expires_at=refresh_expires,
            user_agent=user_agent,
            ip_address=ip_address,
        )

        return RefreshResponse(
            access_token=access_token,
            refresh_token=new_refresh_token,
            expires_in=settings.jwt_access_token_expire_minutes * 60,
        )

    # =========================================================================
    # LOGOUT
    # =========================================================================

    async def logout(
        self,
        refresh_token: str,
        all_sessions: bool = False,
    ) -> None:
        """Logout user by revoking refresh token(s)."""
        payload = self.decode_token(refresh_token)
        if not payload:
            return

        if all_sessions:
            # Revoke all user's refresh tokens
            await self.refresh_token_repo.revoke_all_user_tokens(payload.sub)
        else:
            # Revoke only the provided token
            token_hash = self.hash_token(refresh_token)
            stored_token = await self.refresh_token_repo.get_by_hash(token_hash)
            if stored_token:
                await self.refresh_token_repo.revoke_token(stored_token)

    # =========================================================================
    # EMAIL VERIFICATION
    # =========================================================================

    async def verify_email(self, user_id: str, token: str) -> User:
        """Verify user's email with token."""
        token_hash = self.hash_token(token)
        verification = await self.email_verification_repo.get_valid_verification(
            user_id=user_id,
            token_hash=token_hash,
        )

        if not verification:
            raise ValueError("Invalid or expired verification token")

        # Mark token as used
        await self.email_verification_repo.mark_as_used(verification)

        # Verify user's email
        user = await self.user_repo.get_by_id(user_id)
        if not user:
            raise ValueError("User not found")

        return await self.user_repo.verify_email(user)

    async def resend_verification_email(self, email: str) -> tuple[User, str]:
        """Resend verification email. Returns (user, new_token)."""
        user = await self.user_repo.get_by_email(email)
        if not user:
            raise ValueError("User not found")

        if user.is_verified:
            raise ValueError("Email already verified")

        # Create new verification token
        verification_token = secrets.token_urlsafe(32)
        token_hash = self.hash_token(verification_token)
        expires_at = datetime.now(timezone.utc) + timedelta(hours=24)

        await self.email_verification_repo.create_verification(
            user_id=user.id,
            token_hash=token_hash,
            expires_at=expires_at,
        )

        return user, verification_token

    # =========================================================================
    # PASSWORD RESET
    # =========================================================================

    async def request_password_reset(self, email: str) -> tuple[User, str] | None:
        """
        Request a password reset.
        Returns (user, reset_token) if user exists, None otherwise.
        This method should not reveal if email exists for security.
        """
        if not self.password_reset_repo:
            raise RuntimeError("Password reset repository not configured")

        user = await self.user_repo.get_by_email(email)
        if not user:
            return None

        if not user.is_active:
            return None

        # Invalidate any existing reset tokens for this user
        await self.password_reset_repo.invalidate_user_tokens(user.id)

        # Create new reset token (1 hour expiry)
        reset_token = secrets.token_urlsafe(32)
        token_hash = self.hash_token(reset_token)
        expires_at = datetime.now(timezone.utc) + timedelta(hours=1)

        await self.password_reset_repo.create_token(
            user_id=user.id,
            token_hash=token_hash,
            expires_at=expires_at,
        )

        return user, reset_token

    async def reset_password(self, token: str, new_password: str) -> User:
        """
        Reset user's password with token.
        Returns the user if successful.
        """
        if not self.password_reset_repo:
            raise RuntimeError("Password reset repository not configured")

        token_hash = self.hash_token(token)
        reset_token = await self.password_reset_repo.get_valid_token(token_hash)

        if not reset_token:
            raise ValueError("Invalid or expired reset token")

        # Get user
        user = await self.user_repo.get_by_id(reset_token.user_id)
        if not user:
            raise ValueError("User not found")

        if not user.is_active:
            raise ValueError("Account is inactive")

        # Update password
        new_password_hash = self.hash_password(new_password)
        await self.user_repo.update(user, {"password_hash": new_password_hash})

        # Mark token as used
        await self.password_reset_repo.mark_as_used(reset_token)

        # Revoke all refresh tokens (logout all sessions for security)
        await self.refresh_token_repo.revoke_all_user_tokens(user.id)

        return user

    # =========================================================================
    # CHANGE PASSWORD (for authenticated users)
    # =========================================================================

    async def change_password(
        self,
        user: User,
        current_password: str,
        new_password: str,
    ) -> User:
        """
        Change password for an authenticated user.
        Requires current password verification.
        """
        # Verify current password
        if not self.verify_password(current_password, user.password_hash):
            raise ValueError("Current password is incorrect")

        # Update password
        new_password_hash = self.hash_password(new_password)
        await self.user_repo.update(user, {"password_hash": new_password_hash})

        # Optionally: revoke all refresh tokens except current session
        # For now, we'll keep all sessions active

        return user