"""Subject and Unit Repositories."""

from datetime import datetime, timezone
from typing import Any

from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload, joinedload

from app.domain.entities.subject import SubjectStatus, UnitStatus
from app.infrastructure.database.models.academic import Career, Faculty
from app.infrastructure.database.models.subject import (
    Content,
    ExerciseBank,
    GenerationHistory,
    PromptTemplate,
    QuestionBank,
    Resource,
    Subject,
    Unit,
    UnitProfile,
    VideoScript,
)
from app.infrastructure.repositories.base import BaseRepository, UnitChildRepository


class SubjectRepository(BaseRepository[Subject]):
    """Repository for Subject model operations."""

    def __init__(self, db: AsyncSession) -> None:
        super().__init__(db, Subject)

    async def get_with_relations(self, id: str) -> Subject | None:
        """Get subject with all relations loaded."""
        result = await self.db.execute(
            select(Subject)
            .options(
                selectinload(Subject.career)
                .selectinload(Career.faculty)
                .selectinload(Faculty.university),
                selectinload(Subject.units).selectinload(Unit.content),
                selectinload(Subject.units).selectinload(Unit.question_bank),
                selectinload(Subject.units).selectinload(Unit.exercise_bank),
                selectinload(Subject.units).selectinload(Unit.resources),
                selectinload(Subject.created_by_user),
            )
            .where(Subject.id == id)
        )
        return result.scalar_one_or_none()

    async def get_with_hierarchy(self, subject_id: str) -> Subject | None:
        """Get subject with full academic hierarchy loaded (career, faculty, university)."""
        result = await self.db.execute(
            select(Subject)
            .options(
                selectinload(Subject.career)
                .selectinload(Career.faculty)
                .selectinload(Faculty.university),
            )
            .where(Subject.id == subject_id)
        )
        return result.scalar_one_or_none()

    async def get_by_code_in_career(
        self,
        code: str,
        career_id: str,
        year: int | None = None,
        semester: int | None = None,
        exclude_id: str | None = None,
    ) -> Subject | None:
        """Get subject by code within career and period."""
        query = select(Subject).where(
            func.upper(Subject.code) == code.upper(),
            Subject.career_id == career_id,
        )
        if year:
            query = query.where(Subject.year == year)
        if semester:
            query = query.where(Subject.semester == semester)
        if exclude_id:
            query = query.where(Subject.id != exclude_id)

        result = await self.db.execute(query)
        return result.scalar_one_or_none()

    async def get_all_paginated(
        self,
        *,
        skip: int = 0,
        limit: int = 20,
        search: str | None = None,
        career_id: str | None = None,
        faculty_id: str | None = None,
        university_id: str | None = None,
        status: SubjectStatus | None = None,
        created_by: str | None = None,
    ) -> tuple[list[Subject], int]:
        """Get subjects with pagination and filters."""
        query = select(Subject).options(
            selectinload(Subject.career)
            .selectinload(Career.faculty)
            .selectinload(Faculty.university),
            selectinload(Subject.units).selectinload(Unit.question_bank),
        )
        count_query = select(func.count()).select_from(Subject)

        # Apply filters
        if career_id:
            query = query.where(Subject.career_id == career_id)
            count_query = count_query.where(Subject.career_id == career_id)

        if faculty_id:
            query = query.join(Career).where(Career.faculty_id == faculty_id)
            count_query = count_query.join(Career).where(Career.faculty_id == faculty_id)

        if university_id:
            query = query.join(Career).join(Faculty).where(
                Faculty.university_id == university_id
            )
            count_query = (
                count_query.join(Career)
                .join(Faculty)
                .where(Faculty.university_id == university_id)
            )

        if status:
            query = query.where(Subject.status == status)
            count_query = count_query.where(Subject.status == status)

        if created_by:
            query = query.where(Subject.created_by == created_by)
            count_query = count_query.where(Subject.created_by == created_by)

        if search:
            search_filter = or_(
                Subject.name.ilike(f"%{search}%"),
                Subject.code.ilike(f"%{search}%"),
            )
            query = query.where(search_filter)
            count_query = count_query.where(search_filter)

        count_result = await self.db.execute(count_query)
        total = count_result.scalar() or 0

        query = query.order_by(Subject.updated_at.desc()).offset(skip).limit(limit)
        result = await self.db.execute(query)
        subjects = list(result.scalars().all())

        return subjects, total

    async def create_subject(self, data: dict[str, Any]) -> Subject:
        """Create subject without units (units are added manually)."""
        subject = Subject(**data)
        self.db.add(subject)
        await self.db.commit()
        await self.db.refresh(subject)
        return subject

    async def create_with_units(
        self, data: dict[str, Any], num_units: int
    ) -> Subject:
        """Create subject and its units."""
        subject = Subject(**data)
        self.db.add(subject)
        await self.db.flush()

        # Create empty units
        for i in range(1, num_units + 1):
            unit = Unit(
                subject_id=subject.id,
                number=i,
                status=UnitStatus.EMPTY,
            )
            self.db.add(unit)

        await self.db.commit()
        await self.db.refresh(subject)
        return subject

    async def update_status(self, subject: Subject, status: SubjectStatus) -> Subject:
        """Update subject status."""
        subject.status = status
        await self.db.commit()
        await self.db.refresh(subject)
        return subject

    async def update_prompt(self, subject: Subject, prompt: str) -> Subject:
        """Update subject's master prompt."""
        subject.master_prompt = prompt
        subject.status = SubjectStatus.PROMPT_DEFINED
        await self.db.commit()
        await self.db.refresh(subject)
        return subject

    async def get_for_update(self, subject_id: str) -> Subject | None:
        """
        Get subject with row-level lock for concurrent update protection.

        Use this method when checking status before updates to prevent race conditions.
        Example: Checking if generation is already in progress before starting a new one.
        """
        result = await self.db.execute(
            select(Subject)
            .with_for_update()
            .where(Subject.id == subject_id)
        )
        return result.scalar_one_or_none()

    async def get_for_update_with_relations(self, subject_id: str) -> Subject | None:
        """
        Get subject with row-level lock and relations loaded.

        Use this for operations that need both locking and access to related data.
        """
        result = await self.db.execute(
            select(Subject)
            .options(
                selectinload(Subject.career)
                .selectinload(Career.faculty)
                .selectinload(Faculty.university),
                selectinload(Subject.units),
            )
            .with_for_update()
            .where(Subject.id == subject_id)
        )
        return result.scalar_one_or_none()


class UnitRepository(BaseRepository[Unit]):
    """Repository for Unit model operations."""

    def __init__(self, db: AsyncSession) -> None:
        super().__init__(db, Unit)

    async def get_with_relations(self, id: str) -> Unit | None:
        """Get unit with all relations loaded."""
        result = await self.db.execute(
            select(Unit)
            .options(
                selectinload(Unit.subject),
                selectinload(Unit.content),
                selectinload(Unit.question_bank),
                selectinload(Unit.exercise_bank),
                selectinload(Unit.resources),
            )
            .where(Unit.id == id)
        )
        return result.scalar_one_or_none()

    async def get_by_subject(self, subject_id: str) -> list[Unit]:
        """Get all units for a subject."""
        result = await self.db.execute(
            select(Unit)
            .options(
                selectinload(Unit.content),
                selectinload(Unit.question_bank),
                selectinload(Unit.exercise_bank),
                selectinload(Unit.resources),
            )
            .where(Unit.subject_id == subject_id)
            .order_by(Unit.number)
        )
        return list(result.scalars().all())

    async def get_by_subject_and_number(
        self, subject_id: str, number: int
    ) -> Unit | None:
        """Get unit by subject and number."""
        result = await self.db.execute(
            select(Unit).where(
                Unit.subject_id == subject_id,
                Unit.number == number,
            )
        )
        return result.scalar_one_or_none()

    async def update_status(self, unit: Unit, status: UnitStatus) -> Unit:
        """Update unit status."""
        unit.status = status
        await self.db.commit()
        await self.db.refresh(unit)
        return unit

    async def reorder_units(
        self, subject_id: str, unit_ids: list[str]
    ) -> list[Unit]:
        """
        Reorder units within a subject.

        Args:
            subject_id: Subject ID
            unit_ids: Ordered list of unit IDs representing the new order

        Returns:
            List of updated units in their new order
        """
        # Get all units for the subject
        units = await self.get_by_subject(subject_id)
        unit_map = {u.id: u for u in units}

        # Validate all unit IDs belong to this subject
        for unit_id in unit_ids:
            if unit_id not in unit_map:
                raise ValueError(f"Unit {unit_id} does not belong to subject {subject_id}")

        # Update the number field for each unit based on new order
        updated_units = []
        for new_number, unit_id in enumerate(unit_ids, start=1):
            unit = unit_map[unit_id]
            unit.number = new_number
            updated_units.append(unit)

        await self.db.commit()

        # Refresh all units
        for unit in updated_units:
            await self.db.refresh(unit)

        return updated_units

    async def increment_revision(self, unit: Unit) -> Unit:
        """
        Increment the revision number when learning_context is updated.

        Revision format: REV.0, REV.1, REV.2, etc.
        """
        current_revision = unit.revision or "REV.0"
        try:
            # Parse current revision number
            rev_num = int(current_revision.split(".")[1])
        except (IndexError, ValueError):
            rev_num = 0

        # Increment and update
        unit.revision = f"REV.{rev_num + 1}"
        unit.revision_date = datetime.now(timezone.utc)

        await self.db.commit()
        await self.db.refresh(unit)
        return unit



    async def create_unit(
        self, subject_id: str, title: str, description: str | None = None
    ) -> Unit:
        """Create a new unit for a subject with auto-incremented number."""
        # Get current max number for the subject
        result = await self.db.execute(
            select(func.max(Unit.number)).where(Unit.subject_id == subject_id)
        )
        max_number = result.scalar() or 0

        unit = Unit(
            subject_id=subject_id,
            number=max_number + 1,
            title=title,
            description=description,
            status=UnitStatus.EMPTY,
        )
        self.db.add(unit)
        await self.db.commit()
        await self.db.refresh(unit)
        return unit

    async def delete_unit(self, unit_id: str) -> bool:
        """Delete a unit and renumber remaining units."""
        unit = await self.get_by_id(unit_id)
        if not unit:
            return False

        subject_id = unit.subject_id

        # Delete the unit
        await self.db.delete(unit)
        await self.db.commit()

        # Renumber remaining units
        remaining_units = await self.get_by_subject(subject_id)
        for i, u in enumerate(remaining_units, start=1):
            if u.number != i:
                u.number = i
        await self.db.commit()

        return True

    async def count_by_subject(self, subject_id: str) -> int:
        """Count units for a subject."""
        result = await self.db.execute(
            select(func.count()).select_from(Unit).where(Unit.subject_id == subject_id)
        )
        return result.scalar() or 0

class ContentRepository(UnitChildRepository[Content]):
    """Repository for Content model operations.

    Inherits get_by_unit() and create_or_update() from UnitChildRepository.
    """

    def __init__(self, db: AsyncSession) -> None:
        super().__init__(db, Content)


class QuestionBankRepository(UnitChildRepository[QuestionBank]):
    """Repository for QuestionBank model operations.

    Inherits get_by_unit() and create_or_update() from UnitChildRepository.
    """

    def __init__(self, db: AsyncSession) -> None:
        super().__init__(db, QuestionBank)


class ResourceRepository(BaseRepository[Resource]):
    """Repository for Resource model operations."""

    def __init__(self, db: AsyncSession) -> None:
        super().__init__(db, Resource)

    async def get_by_unit(self, unit_id: str) -> list[Resource]:
        """Get all resources for a unit."""
        result = await self.db.execute(
            select(Resource).where(Resource.unit_id == unit_id)
        )
        return list(result.scalars().all())

    async def get_by_unit_and_type(
        self, unit_id: str, resource_type: str
    ) -> Resource | None:
        """Get resource by unit and type."""
        result = await self.db.execute(
            select(Resource).where(
                Resource.unit_id == unit_id,
                Resource.type == resource_type,
            )
        )
        return result.scalar_one_or_none()

    async def create_or_update(
        self, unit_id: str, resource_type: str, data: dict[str, Any]
    ) -> Resource:
        """Create or update resource for a unit."""
        resource = await self.get_by_unit_and_type(unit_id, resource_type)
        if resource:
            for key, value in data.items():
                if hasattr(resource, key):
                    setattr(resource, key, value)
            await self.db.commit()
            await self.db.refresh(resource)
        else:
            resource = Resource(unit_id=unit_id, type=resource_type, **data)
            self.db.add(resource)
            await self.db.commit()
            await self.db.refresh(resource)
        return resource


class ExerciseBankRepository(UnitChildRepository[ExerciseBank]):
    """Repository for ExerciseBank model operations.

    Inherits get_by_unit() and create_or_update() from UnitChildRepository.
    """

    def __init__(self, db: AsyncSession) -> None:
        super().__init__(db, ExerciseBank)

    async def update_stats(self, exercise_bank: ExerciseBank) -> ExerciseBank:
        """Update exercise counts by difficulty level."""
        exercises = exercise_bank.exercises or []
        basic = sum(1 for e in exercises if e.get("level") == "basic")
        intermediate = sum(1 for e in exercises if e.get("level") == "intermediate")
        advanced = sum(1 for e in exercises if e.get("level") == "advanced")

        exercise_bank.basic_count = basic
        exercise_bank.intermediate_count = intermediate
        exercise_bank.advanced_count = advanced
        exercise_bank.total_exercises = len(exercises)

        await self.db.commit()
        await self.db.refresh(exercise_bank)
        return exercise_bank


# ============================================================================
# New Repositories for criterios2
# ============================================================================


class UnitProfileRepository(UnitChildRepository[UnitProfile]):
    """Repository for UnitProfile model operations.

    Inherits create_or_update() from UnitChildRepository.
    Overrides get_by_unit() to include eager loading of template.
    """

    def __init__(self, db: AsyncSession) -> None:
        super().__init__(db, UnitProfile)

    async def get_by_unit(self, unit_id: str) -> UnitProfile | None:
        """Get profile by unit ID with template eager loaded."""
        result = await self.db.execute(
            select(UnitProfile)
            .options(selectinload(UnitProfile.template))
            .where(UnitProfile.unit_id == unit_id)
        )
        return result.scalar_one_or_none()


class PromptTemplateRepository(BaseRepository[PromptTemplate]):
    """Repository for PromptTemplate model operations."""

    def __init__(self, db: AsyncSession) -> None:
        super().__init__(db, PromptTemplate)

    async def get_all_for_scope(
        self,
        *,
        subject_id: str | None = None,
        career_id: str | None = None,
        include_global: bool = True,
    ) -> list[PromptTemplate]:
        """Get templates available for a given scope."""
        conditions = []

        if subject_id:
            conditions.append(PromptTemplate.subject_id == subject_id)
        if career_id:
            conditions.append(PromptTemplate.career_id == career_id)
        if include_global:
            conditions.append(PromptTemplate.is_global == True)  # noqa: E712

        if not conditions:
            # Return all templates if no scope specified
            result = await self.db.execute(
                select(PromptTemplate).order_by(PromptTemplate.name)
            )
        else:
            result = await self.db.execute(
                select(PromptTemplate)
                .where(or_(*conditions))
                .order_by(PromptTemplate.name)
            )
        return list(result.scalars().all())

    async def get_global_templates(self) -> list[PromptTemplate]:
        """Get all global templates."""
        result = await self.db.execute(
            select(PromptTemplate)
            .where(PromptTemplate.is_global == True)  # noqa: E712
            .order_by(PromptTemplate.name)
        )
        return list(result.scalars().all())


class VideoScriptRepository(UnitChildRepository[VideoScript]):
    """Repository for VideoScript model operations.

    Inherits get_by_unit() and create_or_update() from UnitChildRepository.
    """

    def __init__(self, db: AsyncSession) -> None:
        super().__init__(db, VideoScript)


class GenerationHistoryRepository(BaseRepository[GenerationHistory]):
    """Repository for GenerationHistory model operations."""

    def __init__(self, db: AsyncSession) -> None:
        super().__init__(db, GenerationHistory)

    async def get_by_unit_and_type(
        self, unit_id: str, artifact_type: str
    ) -> list[GenerationHistory]:
        """Get all history entries for a unit and artifact type."""
        result = await self.db.execute(
            select(GenerationHistory)
            .where(
                GenerationHistory.unit_id == unit_id,
                GenerationHistory.artifact_type == artifact_type,
            )
            .order_by(GenerationHistory.version.desc())
        )
        return list(result.scalars().all())

    async def get_latest_version(
        self, unit_id: str, artifact_type: str
    ) -> int:
        """Get the latest version number for a unit and artifact type."""
        result = await self.db.execute(
            select(func.max(GenerationHistory.version))
            .where(
                GenerationHistory.unit_id == unit_id,
                GenerationHistory.artifact_type == artifact_type,
            )
        )
        latest = result.scalar()
        return latest or 0

    async def create_entry(
        self,
        unit_id: str,
        artifact_type: str,
        content_snapshot: dict[str, Any],
        llm_provider: str,
        llm_model: str,
        parameters_used: dict[str, Any],
        prompt_used: str | None = None,
        generated_by: str | None = None,
    ) -> GenerationHistory:
        """Create a new history entry with auto-incremented version."""
        latest_version = await self.get_latest_version(unit_id, artifact_type)
        entry = GenerationHistory(
            unit_id=unit_id,
            artifact_type=artifact_type,
            version=latest_version + 1,
            content_snapshot=content_snapshot,
            llm_provider=llm_provider,
            llm_model=llm_model,
            parameters_used=parameters_used,
            prompt_used=prompt_used,
            generated_by=generated_by,
        )
        self.db.add(entry)
        await self.db.commit()
        await self.db.refresh(entry)
        return entry

    async def mark_as_official(self, history_id: str) -> GenerationHistory | None:
        """Mark a history entry as official and unmark others of same type."""
        entry = await self.get(history_id)
        if not entry:
            return None

        # Unmark all other entries of same unit and type
        await self.db.execute(
            select(GenerationHistory)
            .where(
                GenerationHistory.unit_id == entry.unit_id,
                GenerationHistory.artifact_type == entry.artifact_type,
                GenerationHistory.is_official == True,  # noqa: E712
            )
        )
        # Update all to not official
        result = await self.db.execute(
            select(GenerationHistory).where(
                GenerationHistory.unit_id == entry.unit_id,
                GenerationHistory.artifact_type == entry.artifact_type,
                GenerationHistory.is_official == True,  # noqa: E712
            )
        )
        for old_official in result.scalars().all():
            old_official.is_official = False

        # Mark this one as official
        entry.is_official = True
        await self.db.commit()
        await self.db.refresh(entry)
        return entry

    async def get_official(
        self, unit_id: str, artifact_type: str
    ) -> GenerationHistory | None:
        """Get the official version for a unit and artifact type."""
        result = await self.db.execute(
            select(GenerationHistory).where(
                GenerationHistory.unit_id == unit_id,
                GenerationHistory.artifact_type == artifact_type,
                GenerationHistory.is_official == True,  # noqa: E712
            )
        )
        return result.scalar_one_or_none()