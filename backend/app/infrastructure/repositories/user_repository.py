"""User Repository."""

from datetime import datetime, timezone
from typing import Any

from sqlalchemy import delete, func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.domain.entities.user import UserRole
from app.infrastructure.database.models.user import (
    EmailVerification,
    PasswordResetToken,
    RefreshToken,
    User,
)
from app.infrastructure.repositories.base import BaseRepository


class UserRepository(BaseRepository[User]):
    """Repository for User model operations."""

    def __init__(self, db: AsyncSession) -> None:
        super().__init__(db, User)

    async def get_by_email(self, email: str) -> User | None:
        """Get user by email address."""
        result = await self.db.execute(
            select(User).where(func.lower(User.email) == email.lower())
        )
        return result.scalar_one_or_none()

    async def email_exists(self, email: str) -> bool:
        """Check if email already exists."""
        result = await self.db.execute(
            select(func.count())
            .select_from(User)
            .where(func.lower(User.email) == email.lower())
        )
        return (result.scalar() or 0) > 0

    async def get_users_paginated(
        self,
        *,
        skip: int = 0,
        limit: int = 20,
        role: UserRole | None = None,
        search: str | None = None,
        is_active: bool | None = None,
    ) -> tuple[list[User], int]:
        """Get users with filters and pagination."""
        query = select(User)
        count_query = select(func.count()).select_from(User)

        # Apply filters
        if role:
            query = query.where(User.role == role)
            count_query = count_query.where(User.role == role)

        if is_active is not None:
            query = query.where(User.is_active == is_active)
            count_query = count_query.where(User.is_active == is_active)

        if search:
            search_filter = or_(
                User.email.ilike(f"%{search}%"),
                User.first_name.ilike(f"%{search}%"),
                User.last_name.ilike(f"%{search}%"),
            )
            query = query.where(search_filter)
            count_query = count_query.where(search_filter)

        # Get total count
        count_result = await self.db.execute(count_query)
        total = count_result.scalar() or 0

        # Get paginated results
        query = query.order_by(User.created_at.desc()).offset(skip).limit(limit)
        result = await self.db.execute(query)
        users = list(result.scalars().all())

        return users, total

    async def update_last_login(self, user: User) -> None:
        """Update user's last login timestamp."""
        user.last_login = datetime.now(timezone.utc)
        await self.db.commit()

    async def update_role(self, user: User, role: UserRole) -> User:
        """Update user's role."""
        user.role = role
        await self.db.commit()
        await self.db.refresh(user)
        return user

    async def verify_email(self, user: User) -> User:
        """Mark user's email as verified."""
        user.is_verified = True
        await self.db.commit()
        await self.db.refresh(user)
        return user


class EmailVerificationRepository(BaseRepository[EmailVerification]):
    """Repository for email verification tokens."""

    def __init__(self, db: AsyncSession) -> None:
        super().__init__(db, EmailVerification)

    async def create_verification(
        self,
        user_id: str,
        token_hash: str,
        expires_at: datetime,
    ) -> EmailVerification:
        """Create a new email verification token."""
        verification = EmailVerification(
            user_id=user_id,
            token_hash=token_hash,
            expires_at=expires_at,
        )
        self.db.add(verification)
        await self.db.commit()
        await self.db.refresh(verification)
        return verification

    async def get_valid_verification(
        self,
        user_id: str,
        token_hash: str,
    ) -> EmailVerification | None:
        """Get valid (not used, not expired) verification token."""
        now = datetime.now(timezone.utc)
        result = await self.db.execute(
            select(EmailVerification).where(
                EmailVerification.user_id == user_id,
                EmailVerification.token_hash == token_hash,
                EmailVerification.expires_at > now,
                EmailVerification.used_at.is_(None),
            )
        )
        return result.scalar_one_or_none()

    async def mark_as_used(self, verification: EmailVerification) -> None:
        """Mark verification token as used."""
        verification.used_at = datetime.now(timezone.utc)
        await self.db.commit()

    async def delete_expired(self) -> int:
        """Delete expired or used verification tokens."""
        now = datetime.now(timezone.utc)
        result = await self.db.execute(
            delete(EmailVerification).where(
                or_(
                    EmailVerification.expires_at < now,
                    EmailVerification.used_at.isnot(None),
                )
            )
        )
        await self.db.commit()
        return result.rowcount


class RefreshTokenRepository(BaseRepository[RefreshToken]):
    """Repository for refresh tokens."""

    def __init__(self, db: AsyncSession) -> None:
        super().__init__(db, RefreshToken)

    async def create_token(
        self,
        user_id: str,
        token_hash: str,
        expires_at: datetime,
        user_agent: str | None = None,
        ip_address: str | None = None,
    ) -> RefreshToken:
        """Create a new refresh token."""
        token = RefreshToken(
            user_id=user_id,
            token_hash=token_hash,
            expires_at=expires_at,
            user_agent=user_agent,
            ip_address=ip_address,
        )
        self.db.add(token)
        await self.db.commit()
        await self.db.refresh(token)
        return token

    async def get_by_hash(self, token_hash: str) -> RefreshToken | None:
        """Get refresh token by hash."""
        result = await self.db.execute(
            select(RefreshToken).where(RefreshToken.token_hash == token_hash)
        )
        return result.scalar_one_or_none()

    async def get_valid_token(self, token_hash: str) -> RefreshToken | None:
        """Get valid (not revoked, not expired) refresh token."""
        now = datetime.now(timezone.utc)
        result = await self.db.execute(
            select(RefreshToken).where(
                RefreshToken.token_hash == token_hash,
                RefreshToken.expires_at > now,
                RefreshToken.revoked_at.is_(None),
            )
        )
        return result.scalar_one_or_none()

    async def revoke_token(self, token: RefreshToken) -> None:
        """Revoke a refresh token."""
        token.revoked_at = datetime.now(timezone.utc)
        await self.db.commit()

    async def revoke_all_user_tokens(self, user_id: str) -> int:
        """Revoke all refresh tokens for a user."""
        now = datetime.now(timezone.utc)
        result = await self.db.execute(
            select(RefreshToken).where(
                RefreshToken.user_id == user_id,
                RefreshToken.revoked_at.is_(None),
            )
        )
        tokens = result.scalars().all()
        count = 0
        for token in tokens:
            token.revoked_at = now
            count += 1
        await self.db.commit()
        return count

    async def delete_expired(self) -> int:
        """Delete expired or revoked refresh tokens."""
        now = datetime.now(timezone.utc)
        result = await self.db.execute(
            delete(RefreshToken).where(
                or_(
                    RefreshToken.expires_at < now,
                    RefreshToken.revoked_at.isnot(None),
                )
            )
        )
        await self.db.commit()
        return result.rowcount


class PasswordResetTokenRepository(BaseRepository[PasswordResetToken]):
    """Repository for password reset tokens."""

    def __init__(self, db: AsyncSession) -> None:
        super().__init__(db, PasswordResetToken)

    async def create_token(
        self,
        user_id: str,
        token_hash: str,
        expires_at: datetime,
    ) -> PasswordResetToken:
        """Create a new password reset token."""
        token = PasswordResetToken(
            user_id=user_id,
            token_hash=token_hash,
            expires_at=expires_at,
        )
        self.db.add(token)
        await self.db.commit()
        await self.db.refresh(token)
        return token

    async def get_valid_token(
        self,
        token_hash: str,
    ) -> PasswordResetToken | None:
        """Get valid (not used, not expired) password reset token."""
        now = datetime.now(timezone.utc)
        result = await self.db.execute(
            select(PasswordResetToken).where(
                PasswordResetToken.token_hash == token_hash,
                PasswordResetToken.expires_at > now,
                PasswordResetToken.used_at.is_(None),
            )
        )
        return result.scalar_one_or_none()

    async def mark_as_used(self, token: PasswordResetToken) -> None:
        """Mark password reset token as used."""
        token.used_at = datetime.now(timezone.utc)
        await self.db.commit()

    async def invalidate_user_tokens(self, user_id: str) -> int:
        """Invalidate all unused password reset tokens for a user."""
        now = datetime.now(timezone.utc)
        result = await self.db.execute(
            select(PasswordResetToken).where(
                PasswordResetToken.user_id == user_id,
                PasswordResetToken.used_at.is_(None),
            )
        )
        tokens = result.scalars().all()
        count = 0
        for token in tokens:
            token.used_at = now
            count += 1
        await self.db.commit()
        return count

    async def delete_expired(self) -> int:
        """Delete expired or used password reset tokens."""
        now = datetime.now(timezone.utc)
        result = await self.db.execute(
            delete(PasswordResetToken).where(
                or_(
                    PasswordResetToken.expires_at < now,
                    PasswordResetToken.used_at.isnot(None),
                )
            )
        )
        await self.db.commit()
        return result.rowcount