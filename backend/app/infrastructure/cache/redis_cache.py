"""Redis Cache Implementation."""

import json
import logging
from typing import Any

import redis.asyncio as redis

from app.config import settings

logger = logging.getLogger(__name__)


class RedisCache:
    """Redis cache client for application caching."""

    def __init__(self, db: int | None = None):
        """
        Initialize Redis cache client.

        Args:
            db: Redis database number (defaults to settings.redis_cache_db)
        """
        self._db = db or settings.redis_cache_db
        self._client: redis.Redis | None = None

    async def connect(self) -> None:
        """Connect to Redis."""
        if self._client is None:
            self._client = redis.Redis(
                host=settings.redis_host,
                port=settings.redis_port,
                password=settings.redis_password or None,
                db=self._db,
                decode_responses=True,
            )
            logger.info(f"Connected to Redis cache (db={self._db})")

    async def disconnect(self) -> None:
        """Disconnect from Redis."""
        if self._client:
            await self._client.close()
            self._client = None
            logger.info("Disconnected from Redis cache")

    @property
    def client(self) -> redis.Redis:
        """Get Redis client, raising error if not connected."""
        if self._client is None:
            raise RuntimeError("Redis cache not connected. Call connect() first.")
        return self._client

    async def get(self, key: str) -> Any | None:
        """
        Get value from cache.

        Args:
            key: Cache key

        Returns:
            Cached value or None if not found
        """
        try:
            value = await self.client.get(key)
            if value is not None:
                return json.loads(value)
            return None
        except json.JSONDecodeError:
            return value
        except Exception as e:
            logger.warning(f"Cache get error for key {key}: {e}")
            return None

    async def set(
        self,
        key: str,
        value: Any,
        expire: int | None = None,
    ) -> bool:
        """
        Set value in cache.

        Args:
            key: Cache key
            value: Value to cache (will be JSON serialized)
            expire: Expiration time in seconds (optional)

        Returns:
            True if successful
        """
        try:
            serialized = json.dumps(value) if not isinstance(value, str) else value
            if expire:
                await self.client.setex(key, expire, serialized)
            else:
                await self.client.set(key, serialized)
            return True
        except Exception as e:
            logger.warning(f"Cache set error for key {key}: {e}")
            return False

    async def delete(self, key: str) -> bool:
        """
        Delete key from cache.

        Args:
            key: Cache key

        Returns:
            True if key was deleted
        """
        try:
            result = await self.client.delete(key)
            return result > 0
        except Exception as e:
            logger.warning(f"Cache delete error for key {key}: {e}")
            return False

    async def delete_pattern(self, pattern: str) -> int:
        """
        Delete all keys matching pattern.

        Args:
            pattern: Key pattern (e.g., "user:*")

        Returns:
            Number of keys deleted
        """
        try:
            keys = []
            async for key in self.client.scan_iter(match=pattern):
                keys.append(key)
            if keys:
                return await self.client.delete(*keys)
            return 0
        except Exception as e:
            logger.warning(f"Cache delete_pattern error for {pattern}: {e}")
            return 0

    async def exists(self, key: str) -> bool:
        """Check if key exists in cache."""
        try:
            return await self.client.exists(key) > 0
        except Exception as e:
            logger.warning(f"Cache exists error for key {key}: {e}")
            return False

    async def ttl(self, key: str) -> int:
        """
        Get time to live for key.

        Returns:
            TTL in seconds, -1 if no expiry, -2 if not found
        """
        try:
            return await self.client.ttl(key)
        except Exception as e:
            logger.warning(f"Cache ttl error for key {key}: {e}")
            return -2

    async def incr(self, key: str, amount: int = 1) -> int:
        """Increment key value."""
        try:
            return await self.client.incrby(key, amount)
        except Exception as e:
            logger.warning(f"Cache incr error for key {key}: {e}")
            return 0

    # ==========================================================================
    # Session Management
    # ==========================================================================

    async def set_session(
        self,
        session_id: str,
        data: dict,
        expire: int = 86400,  # 24 hours
    ) -> bool:
        """Store user session data."""
        key = f"session:{session_id}"
        return await self.set(key, data, expire)

    async def get_session(self, session_id: str) -> dict | None:
        """Get user session data."""
        key = f"session:{session_id}"
        return await self.get(key)

    async def delete_session(self, session_id: str) -> bool:
        """Delete user session."""
        key = f"session:{session_id}"
        return await self.delete(key)

    async def delete_user_sessions(self, user_id: str) -> int:
        """Delete all sessions for a user."""
        pattern = f"session:*:{user_id}"
        return await self.delete_pattern(pattern)

    # ==========================================================================
    # JWT Blacklist
    # ==========================================================================

    async def blacklist_token(
        self,
        jti: str,
        expire: int,
    ) -> bool:
        """Add JWT to blacklist."""
        key = f"jwt:blacklist:{jti}"
        return await self.set(key, "1", expire)

    async def is_token_blacklisted(self, jti: str) -> bool:
        """Check if JWT is blacklisted."""
        key = f"jwt:blacklist:{jti}"
        return await self.exists(key)

    # ==========================================================================
    # Rate Limiting
    # ==========================================================================

    async def rate_limit_check(
        self,
        key: str,
        max_requests: int,
        window_seconds: int,
    ) -> tuple[bool, int]:
        """
        Check rate limit.

        Args:
            key: Rate limit key (e.g., "rate:login:{ip}")
            max_requests: Maximum requests allowed
            window_seconds: Time window in seconds

        Returns:
            Tuple of (is_allowed, remaining_requests)
        """
        try:
            current = await self.incr(key)
            if current == 1:
                await self.client.expire(key, window_seconds)

            remaining = max(0, max_requests - current)
            is_allowed = current <= max_requests

            return is_allowed, remaining
        except Exception as e:
            logger.warning(f"Rate limit check error for {key}: {e}")
            return True, max_requests  # Allow on error

    # ==========================================================================
    # Application Cache
    # ==========================================================================

    async def cache_subject(self, subject_id: str, data: dict, expire: int = 3600) -> bool:
        """Cache subject data."""
        key = f"subject:{subject_id}"
        return await self.set(key, data, expire)

    async def get_cached_subject(self, subject_id: str) -> dict | None:
        """Get cached subject data."""
        key = f"subject:{subject_id}"
        return await self.get(key)

    async def invalidate_subject(self, subject_id: str) -> bool:
        """Invalidate cached subject data."""
        key = f"subject:{subject_id}"
        return await self.delete(key)

    async def cache_unit_content(
        self, unit_id: str, content: dict, expire: int = 3600
    ) -> bool:
        """Cache unit content."""
        key = f"unit:content:{unit_id}"
        return await self.set(key, content, expire)

    async def get_cached_unit_content(self, unit_id: str) -> dict | None:
        """Get cached unit content."""
        key = f"unit:content:{unit_id}"
        return await self.get(key)


# Singleton instance
_cache_instance: RedisCache | None = None


async def get_cache() -> RedisCache:
    """Get or create Redis cache singleton."""
    global _cache_instance
    if _cache_instance is None:
        _cache_instance = RedisCache()
        await _cache_instance.connect()
    return _cache_instance


async def close_cache() -> None:
    """Close Redis cache connection."""
    global _cache_instance
    if _cache_instance is not None:
        await _cache_instance.disconnect()
        _cache_instance = None