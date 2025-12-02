"""Pytest configuration and fixtures."""

import asyncio
import os
from collections.abc import AsyncGenerator, Generator
from typing import Any
from unittest.mock import AsyncMock, MagicMock

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.pool import NullPool

from app.config import settings
from app.domain.entities.user import UserRole
from app.infrastructure.database.base import Base
from app.infrastructure.database.models.user import User
from app.api.deps import get_db
from app.main import create_application

# Test database URL - Use PostgreSQL (same as app but different database for isolation)
# Environment variables for test configuration (can override via env)
# Inside Docker, the postgres host is "postgres" (service name), not "localhost"
TEST_POSTGRES_HOST = os.environ.get("TEST_POSTGRES_HOST", os.environ.get("POSTGRES_HOST", "postgres"))
TEST_POSTGRES_PORT = os.environ.get("TEST_POSTGRES_PORT", "5432")
TEST_POSTGRES_DB = os.environ.get("TEST_POSTGRES_DB", "aula_test_db")
TEST_POSTGRES_USER = os.environ.get("TEST_POSTGRES_USER", os.environ.get("POSTGRES_USER", settings.postgres_user))
TEST_POSTGRES_PASSWORD = os.environ.get("TEST_POSTGRES_PASSWORD", os.environ.get("POSTGRES_PASSWORD", settings.postgres_password))

TEST_DATABASE_URL = (
    f"postgresql+asyncpg://{TEST_POSTGRES_USER}:{TEST_POSTGRES_PASSWORD}"
    f"@{TEST_POSTGRES_HOST}:{TEST_POSTGRES_PORT}/{TEST_POSTGRES_DB}"
)


@pytest.fixture(scope="session")
def event_loop() -> Generator[asyncio.AbstractEventLoop, None, None]:
    """Create event loop for async tests."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest_asyncio.fixture(scope="function")
async def test_engine():
    """Create test database engine using PostgreSQL."""
    engine = create_async_engine(
        TEST_DATABASE_URL,
        echo=False,
        poolclass=NullPool,  # Disable pooling for tests to avoid connection issues
    )

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    yield engine

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)

    await engine.dispose()


@pytest_asyncio.fixture(scope="function")
async def test_session(test_engine) -> AsyncGenerator[AsyncSession, None]:
    """Create test database session."""
    async_session = async_sessionmaker(
        test_engine,
        class_=AsyncSession,
        expire_on_commit=False,
    )

    async with async_session() as session:
        yield session
        await session.rollback()


class MockRedisCache:
    """Mock Redis cache for testing that always allows rate limit requests."""

    async def rate_limit_check(
        self, key: str, max_requests: int, window_seconds: int
    ) -> tuple[bool, int]:
        """Always allow requests in tests."""
        return (True, max_requests)

    async def get(self, key: str) -> str | None:
        return None

    async def set(self, key: str, value: str, ttl: int | None = None) -> bool:
        return True

    async def delete(self, key: str) -> int:
        return 1

    async def exists(self, key: str) -> bool:
        return False

    async def blacklist_token(self, jti: str, ttl: int) -> bool:
        return True

    async def is_token_blacklisted(self, jti: str) -> bool:
        return False


@pytest_asyncio.fixture(scope="function")
async def app(test_session: AsyncSession):
    """Create test application."""
    from app.api.deps import get_redis_cache

    application = create_application()

    async def override_get_db() -> AsyncGenerator[AsyncSession, None]:
        yield test_session

    async def override_get_redis_cache() -> MockRedisCache:
        return MockRedisCache()

    application.dependency_overrides[get_db] = override_get_db
    application.dependency_overrides[get_redis_cache] = override_get_redis_cache

    yield application

    application.dependency_overrides.clear()


@pytest_asyncio.fixture(scope="function")
async def client(app) -> AsyncGenerator[AsyncClient, None]:
    """Create test HTTP client."""
    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://test",
    ) as ac:
        yield ac


@pytest_asyncio.fixture
async def test_user(test_session: AsyncSession) -> User:
    """Create a test user."""
    from passlib.context import CryptContext

    pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

    user = User(
        email="test@example.com",
        password_hash=pwd_context.hash("TestPass123!"),
        first_name="Test",
        last_name="User",
        role=UserRole.TEACHER,
        is_active=True,
        is_verified=True,
    )

    test_session.add(user)
    await test_session.commit()
    await test_session.refresh(user)

    return user


@pytest_asyncio.fixture
async def admin_user(test_session: AsyncSession) -> User:
    """Create an admin test user."""
    from passlib.context import CryptContext

    pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

    user = User(
        email="admin@example.com",
        password_hash=pwd_context.hash("AdminPass123!"),
        first_name="Admin",
        last_name="User",
        role=UserRole.ADMIN,
        is_active=True,
        is_verified=True,
    )

    test_session.add(user)
    await test_session.commit()
    await test_session.refresh(user)

    return user


@pytest_asyncio.fixture
async def engineer_user(test_session: AsyncSession) -> User:
    """Create an engineer test user."""
    from passlib.context import CryptContext

    pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

    user = User(
        email="engineer@example.com",
        password_hash=pwd_context.hash("EngineerPass123!"),
        first_name="Engineer",
        last_name="User",
        role=UserRole.ENGINEER,
        is_active=True,
        is_verified=True,
    )

    test_session.add(user)
    await test_session.commit()
    await test_session.refresh(user)

    return user


@pytest_asyncio.fixture
async def auth_headers(test_user: User) -> dict[str, str]:
    """Create authentication headers for test user."""
    from app.domain.services.auth_service import AuthService

    # create_access_token is a static method that takes user_id and returns (token, expires_at)
    token, _ = AuthService.create_access_token(str(test_user.id))
    return {"Authorization": f"Bearer {token}"}


@pytest_asyncio.fixture
async def admin_auth_headers(admin_user: User) -> dict[str, str]:
    """Create authentication headers for admin user."""
    from app.domain.services.auth_service import AuthService

    # create_access_token is a static method that takes user_id and returns (token, expires_at)
    token, _ = AuthService.create_access_token(str(admin_user.id))
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def mock_redis() -> MagicMock:
    """Create mock Redis client."""
    mock = MagicMock()
    mock.get = AsyncMock(return_value=None)
    mock.set = AsyncMock(return_value=True)
    mock.delete = AsyncMock(return_value=1)
    mock.exists = AsyncMock(return_value=0)
    mock.setex = AsyncMock(return_value=True)
    return mock


@pytest.fixture
def mock_celery_task() -> MagicMock:
    """Create mock Celery task."""
    mock = MagicMock()
    mock.delay = MagicMock(return_value=MagicMock(id="test-task-id"))
    mock.apply_async = MagicMock(return_value=MagicMock(id="test-task-id"))
    return mock


@pytest.fixture
def sample_university_data() -> dict[str, Any]:
    """Sample university data for tests."""
    return {
        "name": "Universidad Nacional de Test",
        "code": "UNT",
        "country": "Argentina",
    }


@pytest.fixture
def sample_faculty_data() -> dict[str, Any]:
    """Sample faculty data for tests."""
    return {
        "name": "Facultad de Ingeniería",
        "code": "FI",
    }


@pytest.fixture
def sample_career_data() -> dict[str, Any]:
    """Sample career data for tests."""
    return {
        "name": "Ingeniería en Sistemas",
        "code": "IS",
        "duration_years": 5,
    }


@pytest.fixture
def sample_subject_data() -> dict[str, Any]:
    """Sample subject data for tests."""
    return {
        "name": "Programación I",
        "code": "PROG1",
        "description": "Introducción a la programación",
        "year": 1,
        "semester": 1,
        "hours_per_week": 6,
    }


@pytest.fixture
def sample_unit_data() -> dict[str, Any]:
    """Sample unit data for tests."""
    return {
        "name": "Variables y Tipos de Datos",
        "number": 1,
        "description": "Introducción a variables y tipos de datos básicos",
        "learning_objectives": [
            "Comprender el concepto de variable",
            "Conocer los tipos de datos primitivos",
        ],
    }