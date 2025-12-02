"""Repository Interfaces - Ports for data access."""

from abc import ABC, abstractmethod
from typing import Any, Generic, TypeVar

T = TypeVar("T")


class IBaseRepository(ABC, Generic[T]):
    """Base repository interface for common CRUD operations."""

    @abstractmethod
    async def get_by_id(self, id: str) -> T | None:
        """Get entity by ID."""
        pass

    @abstractmethod
    async def get_all(self) -> list[T]:
        """Get all entities."""
        pass

    @abstractmethod
    async def create(self, data: dict[str, Any]) -> T:
        """Create a new entity."""
        pass

    @abstractmethod
    async def update(self, entity: T, data: dict[str, Any]) -> T:
        """Update an entity."""
        pass

    @abstractmethod
    async def delete(self, entity: T) -> None:
        """Delete an entity."""
        pass

    @abstractmethod
    async def exists(self, id: str) -> bool:
        """Check if entity exists."""
        pass


class IUserRepository(IBaseRepository[T]):
    """User repository interface."""

    @abstractmethod
    async def get_by_email(self, email: str) -> T | None:
        """Get user by email."""
        pass

    @abstractmethod
    async def get_users_paginated(
        self,
        *,
        skip: int = 0,
        limit: int = 20,
        role: str | None = None,
        search: str | None = None,
        is_active: bool | None = None,
    ) -> tuple[list[T], int]:
        """Get users with pagination and filters."""
        pass

    @abstractmethod
    async def update_role(self, user: T, role: str) -> T:
        """Update user's role."""
        pass


class ISubjectRepository(IBaseRepository[T]):
    """Subject repository interface."""

    @abstractmethod
    async def get_with_relations(self, id: str) -> T | None:
        """Get subject with all related entities loaded."""
        pass

    @abstractmethod
    async def get_all_paginated(
        self,
        *,
        skip: int = 0,
        limit: int = 20,
        career_id: str | None = None,
        status: str | None = None,
        search: str | None = None,
    ) -> tuple[list[T], int]:
        """Get subjects with pagination and filters."""
        pass

    @abstractmethod
    async def update_status(self, subject: T, status: str) -> T:
        """Update subject status."""
        pass


class IUnitRepository(IBaseRepository[T]):
    """Unit repository interface."""

    @abstractmethod
    async def get_by_subject(self, subject_id: str) -> list[T]:
        """Get all units for a subject."""
        pass

    @abstractmethod
    async def get_with_relations(self, id: str) -> T | None:
        """Get unit with content and questions loaded."""
        pass


class IWorkflowRepository(IBaseRepository[T]):
    """Workflow repository interface."""

    @abstractmethod
    async def get_by_subject(self, subject_id: str) -> list[T]:
        """Get all workflows for a subject."""
        pass

    @abstractmethod
    async def get_active_by_subject(self, subject_id: str) -> T | None:
        """Get active workflow for a subject."""
        pass

    @abstractmethod
    async def update_status(
        self, workflow: T, status: str, error_message: str | None = None
    ) -> T:
        """Update workflow status."""
        pass

    @abstractmethod
    async def update_progress(self, workflow: T, progress: int) -> T:
        """Update workflow progress percentage."""
        pass