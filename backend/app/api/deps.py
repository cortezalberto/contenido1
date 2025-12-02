"""API Dependencies for Dependency Injection."""

import logging
from collections.abc import AsyncGenerator
from typing import Annotated

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jose import JWTError, jwt
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.domain.entities.user import UserRole
from app.infrastructure.cache.redis_cache import RedisCache, get_cache
from app.infrastructure.database.models.user import User
from app.infrastructure.database.session import get_db_session
from app.infrastructure.repositories.user_repository import UserRepository
from app.infrastructure.repositories.academic_repository import (
    UniversityRepository,
    FacultyRepository,
    CareerRepository,
)
from app.infrastructure.repositories.subject_repository import (
    SubjectRepository,
    UnitRepository,
    ContentRepository,
    QuestionBankRepository,
    ResourceRepository,
    ExerciseBankRepository,
    UnitProfileRepository,
    PromptTemplateRepository,
    VideoScriptRepository,
    GenerationHistoryRepository,
)
from app.infrastructure.repositories.workflow_repository import WorkflowRepository

logger = logging.getLogger(__name__)

security = HTTPBearer()


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """Get database session."""
    async for session in get_db_session():
        yield session


async def get_user_repository(
    db: Annotated[AsyncSession, Depends(get_db)],
) -> UserRepository:
    """Get user repository instance."""
    return UserRepository(db)


# =============================================================================
# Repository Dependencies - Centralized
# =============================================================================


async def get_university_repository(
    db: Annotated[AsyncSession, Depends(get_db)],
) -> UniversityRepository:
    """Get university repository instance."""
    return UniversityRepository(db)


async def get_faculty_repository(
    db: Annotated[AsyncSession, Depends(get_db)],
) -> FacultyRepository:
    """Get faculty repository instance."""
    return FacultyRepository(db)


async def get_career_repository(
    db: Annotated[AsyncSession, Depends(get_db)],
) -> CareerRepository:
    """Get career repository instance."""
    return CareerRepository(db)


async def get_subject_repository(
    db: Annotated[AsyncSession, Depends(get_db)],
) -> SubjectRepository:
    """Get subject repository instance."""
    return SubjectRepository(db)


async def get_unit_repository(
    db: Annotated[AsyncSession, Depends(get_db)],
) -> UnitRepository:
    """Get unit repository instance."""
    return UnitRepository(db)


async def get_content_repository(
    db: Annotated[AsyncSession, Depends(get_db)],
) -> ContentRepository:
    """Get content repository instance."""
    return ContentRepository(db)


async def get_question_bank_repository(
    db: Annotated[AsyncSession, Depends(get_db)],
) -> QuestionBankRepository:
    """Get question bank repository instance."""
    return QuestionBankRepository(db)


async def get_resource_repository(
    db: Annotated[AsyncSession, Depends(get_db)],
) -> ResourceRepository:
    """Get resource repository instance."""
    return ResourceRepository(db)


async def get_exercise_bank_repository(
    db: Annotated[AsyncSession, Depends(get_db)],
) -> ExerciseBankRepository:
    """Get exercise bank repository instance."""
    return ExerciseBankRepository(db)


async def get_unit_profile_repository(
    db: Annotated[AsyncSession, Depends(get_db)],
) -> UnitProfileRepository:
    """Get unit profile repository instance."""
    return UnitProfileRepository(db)


async def get_prompt_template_repository(
    db: Annotated[AsyncSession, Depends(get_db)],
) -> PromptTemplateRepository:
    """Get prompt template repository instance."""
    return PromptTemplateRepository(db)


async def get_video_script_repository(
    db: Annotated[AsyncSession, Depends(get_db)],
) -> VideoScriptRepository:
    """Get video script repository instance."""
    return VideoScriptRepository(db)


async def get_generation_history_repository(
    db: Annotated[AsyncSession, Depends(get_db)],
) -> GenerationHistoryRepository:
    """Get generation history repository instance."""
    return GenerationHistoryRepository(db)


async def get_workflow_repository(
    db: Annotated[AsyncSession, Depends(get_db)],
) -> WorkflowRepository:
    """Get workflow repository instance."""
    return WorkflowRepository(db)


async def get_redis_cache() -> RedisCache:
    """Get Redis cache instance."""
    return await get_cache()


async def get_current_user(
    credentials: Annotated[HTTPAuthorizationCredentials, Depends(security)],
    user_repo: Annotated[UserRepository, Depends(get_user_repository)],
    cache: Annotated[RedisCache, Depends(get_redis_cache)],
) -> User:
    """Get current authenticated user from JWT token."""
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )

    try:
        payload = jwt.decode(
            credentials.credentials,
            settings.jwt_secret_key,
            algorithms=[settings.jwt_algorithm],
        )
        user_id: str | None = payload.get("sub")
        token_type: str | None = payload.get("type")
        jti: str | None = payload.get("jti")

        if user_id is None or token_type != "access":
            raise credentials_exception

        # Check if token is blacklisted (revoked)
        if jti:
            try:
                is_blacklisted = await cache.is_token_blacklisted(jti)
                if is_blacklisted:
                    logger.warning(f"Attempted use of blacklisted token: jti={jti}")
                    raise credentials_exception
            except RuntimeError:
                # Redis not connected - in development, allow access but log warning
                if settings.app_env == "development":
                    logger.warning("Redis not connected - skipping JTI blacklist check")
                else:
                    logger.error("Redis not connected - cannot verify token blacklist")
                    raise credentials_exception

    except JWTError:
        raise credentials_exception

    user = await user_repo.get_by_id(user_id)
    if user is None:
        raise credentials_exception

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User account is inactive",
        )

    return user


async def get_current_active_user(
    current_user: Annotated[User, Depends(get_current_user)],
) -> User:
    """Get current active user."""
    if not current_user.is_verified:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Email not verified",
        )
    return current_user


def require_roles(*allowed_roles: UserRole):
    """Dependency factory to require specific roles."""

    async def role_checker(
        current_user: Annotated[User, Depends(get_current_active_user)],
    ) -> User:
        if current_user.role not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Insufficient permissions",
            )
        return current_user

    return role_checker


# Type aliases for common dependencies
DBSession = Annotated[AsyncSession, Depends(get_db)]
CurrentUser = Annotated[User, Depends(get_current_active_user)]
AdminUser = Annotated[User, Depends(require_roles(UserRole.ADMIN))]
EngineerUser = Annotated[User, Depends(require_roles(UserRole.ADMIN, UserRole.ENGINEER))]
TeacherUser = Annotated[
    User, Depends(require_roles(UserRole.ADMIN, UserRole.ENGINEER, UserRole.TEACHER))
]


# =============================================================================
# Rate Limiting Dependencies
# =============================================================================


class RateLimitExceeded(HTTPException):
    """Exception raised when rate limit is exceeded."""

    def __init__(self, retry_after: int = 60):
        super().__init__(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Too many requests. Please try again later.",
            headers={"Retry-After": str(retry_after)},
        )


def rate_limit(
    max_requests: int = 10,
    window_seconds: int = 60,
    key_prefix: str = "rate",
):
    """
    Rate limiting dependency factory.

    Args:
        max_requests: Maximum number of requests allowed in the window
        window_seconds: Time window in seconds
        key_prefix: Prefix for the rate limit key

    Usage:
        @router.post("/login", dependencies=[Depends(rate_limit(5, 60, "login"))])
    """
    from fastapi import Request

    async def rate_limiter(
        request: Request,
        cache: Annotated[RedisCache, Depends(get_redis_cache)],
    ) -> None:
        # Get client IP for rate limiting key
        client_ip = request.client.host if request.client else "unknown"
        rate_key = f"{key_prefix}:{client_ip}"

        try:
            is_allowed, remaining = await cache.rate_limit_check(
                key=rate_key,
                max_requests=max_requests,
                window_seconds=window_seconds,
            )

            if not is_allowed:
                logger.warning(f"Rate limit exceeded for {client_ip} on {key_prefix}")
                raise RateLimitExceeded(retry_after=window_seconds)

        except RuntimeError:
            # Redis not connected - fail closed in production for security
            if settings.app_env == "production":
                logger.error("Redis not connected - cannot enforce rate limiting, blocking request")
                raise HTTPException(
                    status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                    detail="Service temporarily unavailable",
                )
            else:
                logger.warning("Redis not connected - rate limiting disabled in development")

    return rate_limiter


# Pre-configured rate limiters for common use cases
login_rate_limit = rate_limit(max_requests=5, window_seconds=60, key_prefix="rate:login")
register_rate_limit = rate_limit(max_requests=3, window_seconds=300, key_prefix="rate:register")
password_reset_rate_limit = rate_limit(max_requests=3, window_seconds=300, key_prefix="rate:reset")
api_rate_limit = rate_limit(max_requests=100, window_seconds=60, key_prefix="rate:api")