"""Academic Structure Repositories."""

from typing import Any

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.infrastructure.database.models.academic import Career, Faculty, University
from app.infrastructure.repositories.base import BaseRepository


class UniversityRepository(BaseRepository[University]):
    """Repository for University model operations."""

    def __init__(self, db: AsyncSession) -> None:
        super().__init__(db, University)

    async def get_by_code(self, code: str) -> University | None:
        """Get university by code."""
        result = await self.db.execute(
            select(University).where(func.upper(University.code) == code.upper())
        )
        return result.scalar_one_or_none()

    async def code_exists(self, code: str, exclude_id: str | None = None) -> bool:
        """Check if code already exists."""
        query = select(func.count()).select_from(University).where(
            func.upper(University.code) == code.upper()
        )
        if exclude_id:
            query = query.where(University.id != exclude_id)
        result = await self.db.execute(query)
        return (result.scalar() or 0) > 0

    async def get_with_faculties(self, id: str) -> University | None:
        """Get university with faculties loaded."""
        result = await self.db.execute(
            select(University)
            .options(selectinload(University.faculties))
            .where(University.id == id)
        )
        return result.scalar_one_or_none()

    async def get_all_paginated(
        self,
        *,
        skip: int = 0,
        limit: int = 20,
        search: str | None = None,
    ) -> tuple[list[University], int]:
        """Get universities with pagination."""
        query = select(University).options(selectinload(University.faculties))
        count_query = select(func.count()).select_from(University)

        if search:
            search_filter = University.name.ilike(f"%{search}%") | University.code.ilike(
                f"%{search}%"
            )
            query = query.where(search_filter)
            count_query = count_query.where(search_filter)

        count_result = await self.db.execute(count_query)
        total = count_result.scalar() or 0

        query = query.order_by(University.name).offset(skip).limit(limit)
        result = await self.db.execute(query)
        universities = list(result.scalars().all())

        return universities, total


class FacultyRepository(BaseRepository[Faculty]):
    """Repository for Faculty model operations."""

    def __init__(self, db: AsyncSession) -> None:
        super().__init__(db, Faculty)

    async def get_by_code_and_university(
        self, code: str, university_id: str
    ) -> Faculty | None:
        """Get faculty by code within a university."""
        result = await self.db.execute(
            select(Faculty).where(
                func.upper(Faculty.code) == code.upper(),
                Faculty.university_id == university_id,
            )
        )
        return result.scalar_one_or_none()

    async def code_exists_in_university(
        self, code: str, university_id: str, exclude_id: str | None = None
    ) -> bool:
        """Check if code exists within university."""
        query = (
            select(func.count())
            .select_from(Faculty)
            .where(
                func.upper(Faculty.code) == code.upper(),
                Faculty.university_id == university_id,
            )
        )
        if exclude_id:
            query = query.where(Faculty.id != exclude_id)
        result = await self.db.execute(query)
        return (result.scalar() or 0) > 0

    async def get_with_relations(self, id: str) -> Faculty | None:
        """Get faculty with university and careers loaded."""
        result = await self.db.execute(
            select(Faculty)
            .options(
                selectinload(Faculty.university),
                selectinload(Faculty.careers),
            )
            .where(Faculty.id == id)
        )
        return result.scalar_one_or_none()

    async def get_by_university(self, university_id: str) -> list[Faculty]:
        """Get all faculties for a university (non-paginated)."""
        result = await self.db.execute(
            select(Faculty)
            .options(selectinload(Faculty.university), selectinload(Faculty.careers))
            .where(Faculty.university_id == university_id)
            .order_by(Faculty.name)
        )
        return list(result.scalars().all())

    async def get_by_university_paginated(
        self,
        university_id: str,
        *,
        skip: int = 0,
        limit: int = 20,
        search: str | None = None,
    ) -> tuple[list[Faculty], int]:
        """Get faculties for a university with pagination."""
        query = (
            select(Faculty)
            .options(selectinload(Faculty.university), selectinload(Faculty.careers))
            .where(Faculty.university_id == university_id)
        )
        count_query = (
            select(func.count())
            .select_from(Faculty)
            .where(Faculty.university_id == university_id)
        )

        if search:
            search_filter = Faculty.name.ilike(f"%{search}%") | Faculty.code.ilike(
                f"%{search}%"
            )
            query = query.where(search_filter)
            count_query = count_query.where(search_filter)

        count_result = await self.db.execute(count_query)
        total = count_result.scalar() or 0

        query = query.order_by(Faculty.name).offset(skip).limit(limit)
        result = await self.db.execute(query)
        faculties = list(result.scalars().all())

        return faculties, total

    async def get_all_paginated(
        self,
        *,
        skip: int = 0,
        limit: int = 20,
        search: str | None = None,
        university_id: str | None = None,
    ) -> tuple[list[Faculty], int]:
        """Get all faculties with pagination."""
        query = select(Faculty).options(
            selectinload(Faculty.university), selectinload(Faculty.careers)
        )
        count_query = select(func.count()).select_from(Faculty)

        if university_id:
            query = query.where(Faculty.university_id == university_id)
            count_query = count_query.where(Faculty.university_id == university_id)

        if search:
            search_filter = Faculty.name.ilike(f"%{search}%") | Faculty.code.ilike(
                f"%{search}%"
            )
            query = query.where(search_filter)
            count_query = count_query.where(search_filter)

        count_result = await self.db.execute(count_query)
        total = count_result.scalar() or 0

        query = query.order_by(Faculty.name).offset(skip).limit(limit)
        result = await self.db.execute(query)
        faculties = list(result.scalars().all())

        return faculties, total


class CareerRepository(BaseRepository[Career]):
    """Repository for Career model operations."""

    def __init__(self, db: AsyncSession) -> None:
        super().__init__(db, Career)

    async def get_by_code_and_faculty(
        self, code: str, faculty_id: str
    ) -> Career | None:
        """Get career by code within a faculty."""
        result = await self.db.execute(
            select(Career).where(
                func.upper(Career.code) == code.upper(),
                Career.faculty_id == faculty_id,
            )
        )
        return result.scalar_one_or_none()

    async def code_exists_in_faculty(
        self, code: str, faculty_id: str, exclude_id: str | None = None
    ) -> bool:
        """Check if code exists within faculty."""
        query = (
            select(func.count())
            .select_from(Career)
            .where(
                func.upper(Career.code) == code.upper(),
                Career.faculty_id == faculty_id,
            )
        )
        if exclude_id:
            query = query.where(Career.id != exclude_id)
        result = await self.db.execute(query)
        return (result.scalar() or 0) > 0

    async def get_with_relations(self, id: str) -> Career | None:
        """Get career with faculty and subjects loaded."""
        result = await self.db.execute(
            select(Career)
            .options(
                selectinload(Career.faculty).selectinload(Faculty.university),
                selectinload(Career.subjects),
            )
            .where(Career.id == id)
        )
        return result.scalar_one_or_none()

    async def get_by_faculty(self, faculty_id: str) -> list[Career]:
        """Get all careers for a faculty (non-paginated)."""
        result = await self.db.execute(
            select(Career)
            .options(
                selectinload(Career.faculty).selectinload(Faculty.university),
                selectinload(Career.subjects),
            )
            .where(Career.faculty_id == faculty_id)
            .order_by(Career.name)
        )
        return list(result.scalars().all())

    async def get_by_faculty_paginated(
        self,
        faculty_id: str,
        *,
        skip: int = 0,
        limit: int = 20,
        search: str | None = None,
    ) -> tuple[list[Career], int]:
        """Get careers for a faculty with pagination."""
        query = (
            select(Career)
            .options(
                selectinload(Career.faculty).selectinload(Faculty.university),
                selectinload(Career.subjects),
            )
            .where(Career.faculty_id == faculty_id)
        )
        count_query = (
            select(func.count())
            .select_from(Career)
            .where(Career.faculty_id == faculty_id)
        )

        if search:
            search_filter = Career.name.ilike(f"%{search}%") | Career.code.ilike(
                f"%{search}%"
            )
            query = query.where(search_filter)
            count_query = count_query.where(search_filter)

        count_result = await self.db.execute(count_query)
        total = count_result.scalar() or 0

        query = query.order_by(Career.name).offset(skip).limit(limit)
        result = await self.db.execute(query)
        careers = list(result.scalars().all())

        return careers, total

    async def get_all_paginated(
        self,
        *,
        skip: int = 0,
        limit: int = 20,
        search: str | None = None,
        faculty_id: str | None = None,
        university_id: str | None = None,
    ) -> tuple[list[Career], int]:
        """Get all careers with pagination."""
        query = select(Career).options(
            selectinload(Career.faculty).selectinload(Faculty.university),
            selectinload(Career.subjects),
        )
        count_query = select(func.count()).select_from(Career)

        if faculty_id:
            query = query.where(Career.faculty_id == faculty_id)
            count_query = count_query.where(Career.faculty_id == faculty_id)

        if university_id:
            query = query.join(Faculty).where(Faculty.university_id == university_id)
            count_query = count_query.join(Faculty).where(
                Faculty.university_id == university_id
            )

        if search:
            search_filter = Career.name.ilike(f"%{search}%") | Career.code.ilike(
                f"%{search}%"
            )
            query = query.where(search_filter)
            count_query = count_query.where(search_filter)

        count_result = await self.db.execute(count_query)
        total = count_result.scalar() or 0

        query = query.order_by(Career.name).offset(skip).limit(limit)
        result = await self.db.execute(query)
        careers = list(result.scalars().all())

        return careers, total
