"""Repository Layer - Data Access."""

from app.infrastructure.repositories.base import BaseRepository
from app.infrastructure.repositories.user_repository import UserRepository

__all__ = ["BaseRepository", "UserRepository"]