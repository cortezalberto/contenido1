"""Base Repository with common CRUD operations."""

import logging
from typing import Any, Generic, TypeVar

from sqlalchemy import func, select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.infrastructure.database.base import Base

logger = logging.getLogger(__name__)

ModelType = TypeVar("ModelType", bound=Base)


class RepositoryError(Exception):
    """Base exception for repository errors."""

    pass


class BaseRepository(Generic[ModelType]):
    """Base repository with common CRUD operations."""

    def __init__(self, db: AsyncSession, model: type[ModelType]) -> None:
        self.db = db
        self.model = model

    async def _safe_commit(self) -> None:
        """Safely commit transaction with rollback on error."""
        try:
            await self.db.commit()
        except SQLAlchemyError as e:
            logger.error(f"Database commit error: {e}")
            await self.db.rollback()
            raise RepositoryError(f"Database operation failed: {e}") from e

    async def get_by_id(self, id: str) -> ModelType | None:
        """Get a record by ID."""
        result = await self.db.execute(
            select(self.model).where(self.model.id == id)
        )
        return result.scalar_one_or_none()

    async def get_all(
        self,
        *,
        skip: int = 0,
        limit: int | None = None,
        order_by: Any | None = None,
    ) -> list[ModelType]:
        """Get all records with pagination."""
        # Enforce pagination limits
        if limit is None:
            limit = settings.default_page_size
        limit = min(max(limit, 1), settings.max_page_size)
        skip = max(skip, 0)

        query = select(self.model)
        if order_by is not None:
            query = query.order_by(order_by)
        query = query.offset(skip).limit(limit)
        result = await self.db.execute(query)
        return list(result.scalars().all())

    async def count(self) -> int:
        """Count all records."""
        result = await self.db.execute(
            select(func.count()).select_from(self.model)
        )
        return result.scalar() or 0

    async def create(self, obj_in: dict[str, Any]) -> ModelType:
        """Create a new record."""
        try:
            db_obj = self.model(**obj_in)
            self.db.add(db_obj)
            await self._safe_commit()
            await self.db.refresh(db_obj)
            return db_obj
        except SQLAlchemyError as e:
            logger.error(f"Error creating {self.model.__name__}: {e}")
            await self.db.rollback()
            raise RepositoryError(f"Failed to create record: {e}") from e

    async def update(
        self,
        db_obj: ModelType,
        obj_in: dict[str, Any],
    ) -> ModelType:
        """Update an existing record."""
        try:
            for field, value in obj_in.items():
                if hasattr(db_obj, field) and value is not None:
                    setattr(db_obj, field, value)
            await self._safe_commit()
            await self.db.refresh(db_obj)
            return db_obj
        except SQLAlchemyError as e:
            logger.error(f"Error updating {self.model.__name__}: {e}")
            await self.db.rollback()
            raise RepositoryError(f"Failed to update record: {e}") from e

    async def delete(self, db_obj: ModelType) -> None:
        """Delete a record."""
        try:
            # Note: session.delete() is synchronous in SQLAlchemy async
            self.db.delete(db_obj)
            await self._safe_commit()
        except SQLAlchemyError as e:
            logger.error(f"Error deleting {self.model.__name__}: {e}")
            await self.db.rollback()
            raise RepositoryError(f"Failed to delete record: {e}") from e

    async def exists(self, id: str) -> bool:
        """Check if a record exists."""
        result = await self.db.execute(
            select(func.count()).select_from(self.model).where(self.model.id == id)
        )
        return (result.scalar() or 0) > 0


class UnitChildRepository(BaseRepository[ModelType]):
    """Base repository for models that belong to a Unit (1:1 relationship).

    This class provides common operations for models like Content, QuestionBank,
    ExerciseBank, UnitProfile, and VideoScript that have a unit_id foreign key.

    Subclasses should:
    - Set the model in __init__ via super().__init__(db, ModelClass)
    - Override get_by_unit() if custom loading (e.g., selectinload) is needed
    """

    async def get_by_unit(self, unit_id: str) -> ModelType | None:
        """Get record by unit ID.

        Override this method if you need eager loading of relationships.
        """
        result = await self.db.execute(
            select(self.model).where(self.model.unit_id == unit_id)
        )
        return result.scalar_one_or_none()

    async def create_or_update(
        self, unit_id: str, data: dict[str, Any]
    ) -> ModelType:
        """Create or update record for a unit.

        This is an upsert operation - if a record exists for the unit,
        it updates it; otherwise creates a new one.

        Args:
            unit_id: The unit ID to create/update for
            data: Dictionary of field values to set

        Returns:
            The created or updated model instance
        """
        obj = await self.get_by_unit(unit_id)
        if obj:
            # Update existing
            for key, value in data.items():
                if hasattr(obj, key) and value is not None:
                    setattr(obj, key, value)
            await self.db.commit()
            await self.db.refresh(obj)
        else:
            # Create new
            obj = self.model(unit_id=unit_id, **data)
            self.db.add(obj)
            await self.db.commit()
            await self.db.refresh(obj)
        return obj

    async def delete_by_unit(self, unit_id: str) -> bool:
        """Delete record by unit ID.

        Returns:
            True if a record was deleted, False if no record existed
        """
        obj = await self.get_by_unit(unit_id)
        if obj:
            self.db.delete(obj)
            await self.db.commit()
            return True
        return False