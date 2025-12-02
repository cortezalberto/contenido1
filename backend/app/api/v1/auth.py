"""Authentication Endpoints - HU-001 to HU-005."""

import logging
from typing import Annotated

from fastapi import APIRouter, Cookie, Depends, HTTPException, Request, Response, status

logger = logging.getLogger(__name__)
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import (
    CurrentUser,
    get_db,
    get_redis_cache,
    login_rate_limit,
    password_reset_rate_limit,
    register_rate_limit,
)
from app.config import settings
from app.domain.services.auth_service import AuthService
from app.infrastructure.cache.redis_cache import RedisCache
from app.infrastructure.celery.tasks.email_tasks import (
    send_password_reset_email_task,
    send_verification_email_task,
)
from app.infrastructure.repositories.user_repository import (
    EmailVerificationRepository,
    PasswordResetTokenRepository,
    RefreshTokenRepository,
    UserRepository,
)
from app.schemas.auth import (
    ChangePasswordRequest,
    ForgotPasswordRequest,
    LoginRequest,
    LoginResponse,
    LoginResponseWithoutRefresh,
    LogoutRequest,
    RefreshRequest,
    RefreshResponse,
    RefreshResponseWithoutRefresh,
    RegisterRequest,
    ResetPasswordRequest,
    UserBasicResponse,
    VerifyEmailRequest,
)
from app.schemas.base import MessageResponse
from app.schemas.user import UserProfileResponse

router = APIRouter()
security = HTTPBearer()

# Cookie configuration
REFRESH_TOKEN_COOKIE_NAME = "refresh_token"
REFRESH_TOKEN_MAX_AGE = settings.jwt_refresh_token_expire_days * 24 * 60 * 60  # days to seconds


def set_refresh_token_cookie(response: Response, refresh_token: str) -> None:
    """Set the refresh token as an httpOnly cookie."""
    response.set_cookie(
        key=REFRESH_TOKEN_COOKIE_NAME,
        value=refresh_token,
        max_age=REFRESH_TOKEN_MAX_AGE,
        httponly=True,
        secure=settings.cookie_secure_flag,
        samesite=settings.cookie_samesite,
        domain=settings.cookie_domain,
        path="/api/v1/auth",  # Restrict to auth endpoints only
    )


def delete_refresh_token_cookie(response: Response) -> None:
    """Delete the refresh token cookie."""
    response.delete_cookie(
        key=REFRESH_TOKEN_COOKIE_NAME,
        httponly=True,
        secure=settings.cookie_secure_flag,
        samesite=settings.cookie_samesite,
        domain=settings.cookie_domain,
        path="/api/v1/auth",
    )


async def get_auth_service(
    db: Annotated[AsyncSession, Depends(get_db)],
) -> AuthService:
    """Dependency to get auth service."""
    return AuthService(
        user_repo=UserRepository(db),
        email_verification_repo=EmailVerificationRepository(db),
        refresh_token_repo=RefreshTokenRepository(db),
        password_reset_repo=PasswordResetTokenRepository(db),
    )


# =============================================================================
# HU-001: User Registration
# =============================================================================


@router.post(
    "/register",
    response_model=UserBasicResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Register a new user",
    description="Register a new user account. A verification email will be sent.",
    dependencies=[Depends(register_rate_limit)],
)
async def register(
    data: RegisterRequest,
    auth_service: Annotated[AuthService, Depends(get_auth_service)],
) -> UserBasicResponse:
    """
    Register a new user.

    - **email**: Valid email address (will be lowercased)
    - **password**: Min 8 chars, must include uppercase, lowercase, digit, special char
    - **confirm_password**: Must match password
    - **first_name**: User's first name
    - **last_name**: User's last name

    Returns the created user. An email verification link will be sent.
    """
    try:
        user, verification_token = await auth_service.register_user(
            email=data.email,
            password=data.password,
            first_name=data.first_name,
            last_name=data.last_name,
        )

        # Send verification email via Celery task
        send_verification_email_task.delay(
            to_email=user.email,
            verification_token=verification_token,
            user_name=f"{user.first_name} {user.last_name}",
        )

        return UserBasicResponse(
            id=user.id,
            email=user.email,
            first_name=user.first_name,
            last_name=user.last_name,
            role=user.role,
            is_active=user.is_active,
            is_verified=user.is_verified,
        )

    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(e),
        )


# =============================================================================
# HU-002: User Login
# =============================================================================


@router.post(
    "/login",
    response_model=LoginResponseWithoutRefresh,
    summary="Login and get tokens",
    description="Authenticate user and receive access token. Refresh token is set as httpOnly cookie.",
    dependencies=[Depends(login_rate_limit)],
)
async def login(
    data: LoginRequest,
    request: Request,
    response: Response,
    auth_service: Annotated[AuthService, Depends(get_auth_service)],
) -> LoginResponseWithoutRefresh:
    """
    Authenticate user and get JWT tokens.

    - **email**: User's email address
    - **password**: User's password

    Returns access_token in response body. Refresh token is set as httpOnly cookie.
    """
    try:
        auth_result = await auth_service.authenticate_user(
            email=data.email,
            password=data.password,
            user_agent=request.headers.get("user-agent"),
            ip_address=request.client.host if request.client else None,
        )

        # Set refresh token as httpOnly cookie
        set_refresh_token_cookie(response, auth_result.refresh_token)

        # Return response without refresh token in body
        return LoginResponseWithoutRefresh(
            access_token=auth_result.access_token,
            token_type=auth_result.token_type,
            expires_in=auth_result.expires_in,
            user=auth_result.user,
        )
    except ValueError as e:
        error_msg = str(e)
        if error_msg == "Email not verified":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=error_msg,
            )
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials",
        )


# =============================================================================
# HU-003: Token Refresh
# =============================================================================


@router.post(
    "/refresh",
    response_model=RefreshResponseWithoutRefresh,
    summary="Refresh access token",
    description="Get a new access token using refresh token from httpOnly cookie.",
)
async def refresh_token(
    request: Request,
    response: Response,
    auth_service: Annotated[AuthService, Depends(get_auth_service)],
    refresh_token: Annotated[str | None, Cookie(alias=REFRESH_TOKEN_COOKIE_NAME)] = None,
) -> RefreshResponseWithoutRefresh:
    """
    Refresh access token using refresh token from httpOnly cookie.

    Refresh token is automatically read from the httpOnly cookie.
    Returns new access_token in response body. New refresh token is set as httpOnly cookie.
    """
    if not refresh_token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Refresh token not found",
        )

    try:
        tokens = await auth_service.refresh_tokens(
            refresh_token=refresh_token,
            user_agent=request.headers.get("user-agent"),
            ip_address=request.client.host if request.client else None,
        )

        # Set new refresh token as httpOnly cookie
        set_refresh_token_cookie(response, tokens.refresh_token)

        # Return response without refresh token in body
        return RefreshResponseWithoutRefresh(
            access_token=tokens.access_token,
            token_type=tokens.token_type,
            expires_in=tokens.expires_in,
        )
    except ValueError as e:
        # Clear the invalid cookie
        delete_refresh_token_cookie(response)
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(e),
        )


# =============================================================================
# HU-004: Logout
# =============================================================================


@router.post(
    "/logout",
    response_model=MessageResponse,
    summary="Logout user",
    description="Revoke tokens and blacklist access token to logout.",
)
async def logout(
    response: Response,
    auth_service: Annotated[AuthService, Depends(get_auth_service)],
    cache: Annotated[RedisCache, Depends(get_redis_cache)],
    refresh_token: Annotated[str | None, Cookie(alias=REFRESH_TOKEN_COOKIE_NAME)] = None,
    access_token: str | None = None,
    all_sessions: bool = False,
) -> MessageResponse:
    """
    Logout user by revoking refresh token and blacklisting access token.

    Refresh token is automatically read from the httpOnly cookie.
    - **access_token**: Optional access token to blacklist immediately (in request body)
    - **all_sessions**: If true, revoke all user's refresh tokens

    Returns success message.
    """
    # Blacklist access token if provided
    if access_token:
        payload = auth_service.decode_token(access_token)
        if payload and payload.jti:
            # Calculate remaining TTL for the blacklist entry
            from datetime import datetime, timezone

            now = datetime.now(timezone.utc)
            remaining_seconds = max(0, int((payload.exp - now).total_seconds()))
            if remaining_seconds > 0:
                try:
                    await cache.blacklist_token(payload.jti, remaining_seconds)
                except RuntimeError as e:
                    # Redis not connected - log warning but continue logout
                    # The token will still be revoked at the refresh token level
                    # and will naturally expire based on its TTL
                    logger.warning(
                        f"Failed to blacklist access token during logout: {e}. "
                        "Token will expire naturally based on TTL."
                    )

    # Revoke refresh token if present
    if refresh_token:
        await auth_service.logout(
            refresh_token=refresh_token,
            all_sessions=all_sessions,
        )

    # Always delete the cookie
    delete_refresh_token_cookie(response)

    return MessageResponse(message="Logged out successfully")


# =============================================================================
# Email Verification
# =============================================================================


@router.post(
    "/verify-email/{user_id}",
    response_model=MessageResponse,
    summary="Verify email address",
    description="Verify user's email using the token sent via email.",
)
async def verify_email(
    user_id: str,
    data: VerifyEmailRequest,
    auth_service: Annotated[AuthService, Depends(get_auth_service)],
) -> MessageResponse:
    """
    Verify user's email address.

    - **user_id**: User ID (from URL path)
    - **token**: Verification token from email (in request body)

    Returns success message if email is verified.
    """
    try:
        await auth_service.verify_email(user_id=user_id, token=data.token)
        return MessageResponse(message="Email verified successfully")
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )


@router.post(
    "/resend-verification",
    response_model=MessageResponse,
    summary="Resend verification email",
    description="Resend the email verification link.",
    dependencies=[Depends(password_reset_rate_limit)],
)
async def resend_verification(
    email: str,
    auth_service: Annotated[AuthService, Depends(get_auth_service)],
) -> MessageResponse:
    """
    Resend verification email.

    - **email**: User's email address

    Returns success message. Email will be sent if user exists and is not verified.
    """
    try:
        user, token = await auth_service.resend_verification_email(email)
        # Send verification email via Celery task
        send_verification_email_task.delay(
            to_email=user.email,
            verification_token=token,
            user_name=f"{user.first_name} {user.last_name}",
        )
        return MessageResponse(message="Verification email sent")
    except ValueError as e:
        # Don't reveal if user exists or not
        if "already verified" in str(e).lower():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already verified",
            )
        return MessageResponse(message="Verification email sent")


# =============================================================================
# HU-005: Get Current User
# =============================================================================


@router.get(
    "/me",
    response_model=UserProfileResponse,
    summary="Get current user",
    description="Get the currently authenticated user's profile.",
)
async def get_current_user_profile(
    current_user: CurrentUser,
) -> UserProfileResponse:
    """
    Get current authenticated user's profile.

    Requires valid access token in Authorization header.
    """
    return UserProfileResponse(
        id=current_user.id,
        email=current_user.email,
        first_name=current_user.first_name,
        last_name=current_user.last_name,
        role=current_user.role,
        is_active=current_user.is_active,
        is_verified=current_user.is_verified,
        last_login=current_user.last_login,
        created_at=current_user.created_at,
    )


# =============================================================================
# Password Reset
# =============================================================================


@router.post(
    "/forgot-password",
    response_model=MessageResponse,
    summary="Request password reset",
    description="Request a password reset email.",
    dependencies=[Depends(password_reset_rate_limit)],
)
async def forgot_password(
    data: ForgotPasswordRequest,
    auth_service: Annotated[AuthService, Depends(get_auth_service)],
) -> MessageResponse:
    """
    Request a password reset link.

    - **email**: User's email address

    Returns success message. If email exists, a reset link will be sent.
    Does not reveal if email exists for security.
    """
    result = await auth_service.request_password_reset(data.email)

    if result:
        user, reset_token = result
        # Send password reset email via Celery task
        send_password_reset_email_task.delay(
            to_email=user.email,
            reset_token=reset_token,
            user_name=f"{user.first_name} {user.last_name}",
        )

    # Always return success to prevent email enumeration
    return MessageResponse(
        message="If an account exists with that email, a password reset link has been sent"
    )


@router.post(
    "/reset-password",
    response_model=MessageResponse,
    summary="Reset password with token",
    description="Reset password using the token from email.",
    dependencies=[Depends(password_reset_rate_limit)],
)
async def reset_password(
    data: ResetPasswordRequest,
    auth_service: Annotated[AuthService, Depends(get_auth_service)],
) -> MessageResponse:
    """
    Reset password using reset token.

    - **token**: Reset token from email
    - **new_password**: New password
    - **confirm_password**: Confirm new password

    Returns success message if password is reset.
    """
    try:
        await auth_service.reset_password(
            token=data.token,
            new_password=data.new_password,
        )
        return MessageResponse(message="Password reset successfully")
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )


# =============================================================================
# Change Password (authenticated)
# =============================================================================


@router.post(
    "/change-password",
    response_model=MessageResponse,
    summary="Change password",
    description="Change password for authenticated user.",
)
async def change_password(
    data: ChangePasswordRequest,
    current_user: CurrentUser,
    auth_service: Annotated[AuthService, Depends(get_auth_service)],
) -> MessageResponse:
    """
    Change password for authenticated user.

    - **current_password**: Current password (verification)
    - **new_password**: New password
    - **confirm_password**: Confirm new password

    Requires valid access token in Authorization header.
    """
    try:
        await auth_service.change_password(
            user=current_user,
            current_password=data.current_password,
            new_password=data.new_password,
        )
        return MessageResponse(message="Password changed successfully")
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )