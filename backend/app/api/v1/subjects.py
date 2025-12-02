"""Subject Endpoints - HU-009 to HU-011."""

import logging
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status

from app.api.deps import (
    CurrentUser,
    EngineerUser,
    get_subject_repository,
    get_unit_repository,
    get_career_repository,
    get_workflow_repository,
)
from app.domain.entities.subject import SubjectStatus, UnitStatus
from app.domain.entities.user import UserRole
from app.domain.entities.workflow import WorkflowStatus, WorkflowType
from app.infrastructure.celery.tasks.content_tasks import generate_content_task
from app.infrastructure.database.models.subject import Subject
from app.infrastructure.database.models.user import User
from app.infrastructure.repositories.academic_repository import CareerRepository
from app.infrastructure.repositories.subject_repository import (
    SubjectRepository,
    UnitRepository,
)
from app.infrastructure.repositories.workflow_repository import WorkflowRepository
from app.schemas.base import PaginatedResponse
from app.schemas.subject import (
    UnitCreate,
    SubjectCreate,
    SubjectListResponse,
    SubjectPromptUpdate,
    SubjectResponse,
    SubjectStatusResponse,
    SubjectUpdate,
    UnitResponse,
    UnitsReorderRequest,
)
from app.schemas.workflow import GenerateContentRequest, GenerateContentResponse

logger = logging.getLogger(__name__)

router = APIRouter()


def check_subject_access(subject: Subject, user: User) -> None:
    """
    Check if user has access to view/modify this subject.

    Access rules:
    - Admin: Full access to all subjects
    - Engineer: Access to subjects they created or in their assigned universities
    - Teacher: Access only to subjects they created

    Raises HTTPException 403 if access denied.
    """
    # Admins have full access
    if user.role == UserRole.ADMIN:
        return

    # Engineers and Teachers can access subjects they created
    if subject.created_by == user.id:
        return

    # Engineers have broader access (could be extended to check university assignments)
    if user.role == UserRole.ENGINEER:
        # For now, engineers can see all subjects (can be restricted later based on university assignments)
        return

    # Teachers can only see their own subjects
    if user.role == UserRole.TEACHER:
        logger.warning(
            f"Access denied: Teacher {user.id} tried to access subject {subject.id} created by {subject.created_by}"
        )
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You don't have permission to access this subject",
        )


# =============================================================================
# HU-010: LIST SUBJECTS (Dashboard)
# =============================================================================


@router.get(
    "",
    response_model=PaginatedResponse[SubjectListResponse],
    summary="List subjects",
    description="Get paginated list of subjects (Dashboard).",
)
async def list_subjects(
    current_user: CurrentUser,
    repo: Annotated[SubjectRepository, Depends(get_subject_repository)],
    page: int = Query(default=1, ge=1),
    size: int = Query(default=20, ge=1, le=100),
    search: str | None = None,
    career_id: str | None = None,
    faculty_id: str | None = None,
    university_id: str | None = None,
    status: SubjectStatus | None = None,
) -> PaginatedResponse[SubjectListResponse]:
    """
    List all subjects with pagination (Dashboard).

    - **page**: Page number (default 1)
    - **size**: Items per page (default 20, max 100)
    - **search**: Search in name or code (optional)
    - **career_id**: Filter by career (optional)
    - **faculty_id**: Filter by faculty (optional)
    - **university_id**: Filter by university (optional)
    - **status**: Filter by status (optional)
    """
    skip = (page - 1) * size
    subjects, total = await repo.get_all_paginated(
        skip=skip,
        limit=size,
        search=search,
        career_id=career_id,
        faculty_id=faculty_id,
        university_id=university_id,
        status=status,
    )

    items = []
    for s in subjects:
        units_completed = sum(
            1 for u in s.units if u.status in [UnitStatus.CONTENT_READY, UnitStatus.COMPLETE]
        )
        has_questions = any(u.question_bank for u in s.units if hasattr(u, "question_bank"))

        items.append(
            SubjectListResponse(
                id=s.id,
                name=s.name,
                code=s.code,
                career_name=s.career.name if s.career else None,
                faculty_name=s.career.faculty.name if s.career and s.career.faculty else None,
                university_name=s.career.faculty.university.name
                if s.career and s.career.faculty and s.career.faculty.university
                else None,
                status=s.status,
                num_units=s.num_units,
                units_completed=units_completed,
                has_prompt=bool(s.master_prompt),
                has_questions=has_questions,
                moodle_course_url=s.moodle_course_url,
                updated_at=s.updated_at,
            )
        )

    return PaginatedResponse.create(
        items=items,
        total=total,
        page=page,
        size=size,
    )


# =============================================================================
# GET SUBJECT BY ID
# =============================================================================


@router.get(
    "/{subject_id}",
    response_model=SubjectResponse,
    summary="Get subject",
    description="Get a specific subject by ID.",
)
async def get_subject(
    subject_id: str,
    current_user: CurrentUser,
    repo: Annotated[SubjectRepository, Depends(get_subject_repository)],
) -> SubjectResponse:
    """Get subject by ID with full details."""
    subject = await repo.get_with_relations(subject_id)
    if not subject:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Subject not found",
        )

    # Check access control
    check_subject_access(subject, current_user)

    units_completed = sum(
        1 for u in subject.units if u.status in [UnitStatus.CONTENT_READY, UnitStatus.COMPLETE]
    )

    return SubjectResponse(
        id=subject.id,
        name=subject.name,
        code=subject.code,
        career_id=subject.career_id,
        career_name=subject.career.name if subject.career else None,
        faculty_name=subject.career.faculty.name
        if subject.career and subject.career.faculty
        else None,
        university_name=subject.career.faculty.university.name
        if subject.career and subject.career.faculty and subject.career.faculty.university
        else None,
        num_units=len(subject.units) if subject.units else 0,
        num_partials=subject.num_partials,
        num_globals=subject.num_globals,
        year=subject.year,
        semester=subject.semester,
        responsible=subject.responsible,
        description=subject.description,
        master_prompt=subject.master_prompt,
        status=subject.status,
        moodle_course_id=subject.moodle_course_id,
        moodle_course_url=subject.moodle_course_url,
        units_completed=units_completed,
        created_by=subject.created_by,
        created_at=subject.created_at,
        updated_at=subject.updated_at,
    )


# =============================================================================
# GET SUBJECT STATUS
# =============================================================================


@router.get(
    "/{subject_id}/status",
    response_model=SubjectStatusResponse,
    summary="Get subject generation status",
    description="Get detailed status of content generation for a subject.",
)
async def get_subject_status(
    subject_id: str,
    current_user: CurrentUser,
    repo: Annotated[SubjectRepository, Depends(get_subject_repository)],
) -> SubjectStatusResponse:
    """Get subject's generation status details."""
    subject = await repo.get_with_relations(subject_id)
    if not subject:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Subject not found",
        )

    # Check access control
    check_subject_access(subject, current_user)

    units_with_content = sum(1 for u in subject.units if u.content)
    units_with_questions = sum(1 for u in subject.units if u.question_bank)
    units_with_resources = sum(1 for u in subject.units if u.resources)

    # Get active workflow if any
    active_workflow = next(
        (w for w in subject.workflows if w.is_in_progress),
        None,
    ) if hasattr(subject, "workflows") else None

    return SubjectStatusResponse(
        id=subject.id,
        status=subject.status,
        units_total=subject.num_units,
        units_with_content=units_with_content,
        units_with_questions=units_with_questions,
        units_with_resources=units_with_resources,
        moodle_built=bool(subject.moodle_course_id),
        active_workflow_id=active_workflow.id if active_workflow else None,
    )


# =============================================================================
# GET SUBJECT UNITS
# =============================================================================


@router.get(
    "/{subject_id}/units",
    response_model=list[UnitResponse],
    summary="Get subject units",
    description="Get all units for a subject.",
)
async def get_subject_units(
    subject_id: str,
    current_user: CurrentUser,
    subject_repo: Annotated[SubjectRepository, Depends(get_subject_repository)],
    unit_repo: Annotated[UnitRepository, Depends(get_unit_repository)],
) -> list[UnitResponse]:
    """Get all units for a subject."""
    # Verify subject exists and check access
    subject = await subject_repo.get_by_id(subject_id)
    if not subject:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Subject not found",
        )

    # Check access control
    check_subject_access(subject, current_user)

    units = await unit_repo.get_by_subject(subject_id)

    return [
        UnitResponse(
            id=u.id,
            subject_id=u.subject_id,
            number=u.number,
            title=u.title,
            description=u.description,
            learning_context=u.learning_context,
            status=u.status,
            revision=u.revision,
            revision_date=u.revision_date,
            has_content=bool(u.content),
            has_questions=bool(u.question_bank),
            has_exercises=bool(u.exercise_bank),
            has_video=any(r.type == "video" for r in u.resources),
            has_infographic=any(r.type == "infographic" for r in u.resources),
            has_presentation=any(r.type == "presentation" for r in u.resources),
            created_at=u.created_at,
            updated_at=u.updated_at,
        )
        for u in units
    ]




# =============================================================================
# CREATE UNIT
# =============================================================================


@router.post(
    "/{subject_id}/units",
    response_model=UnitResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create unit",
    description="Create a new unit for a subject. Engineer/Admin only.",
)
async def create_unit(
    subject_id: str,
    data: UnitCreate,
    current_user: EngineerUser,
    subject_repo: Annotated[SubjectRepository, Depends(get_subject_repository)],
    unit_repo: Annotated[UnitRepository, Depends(get_unit_repository)],
) -> UnitResponse:
    """Create a new unit for a subject."""
    # Verify subject exists
    subject = await subject_repo.get_by_id(subject_id)
    if not subject:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Subject not found",
        )

    # Check access control
    check_subject_access(subject, current_user)

    # Create unit
    unit = await unit_repo.create_unit(
        subject_id=subject_id,
        title=data.title,
        description=data.description,
    )

    return UnitResponse(
        id=unit.id,
        subject_id=unit.subject_id,
        number=unit.number,
        title=unit.title,
        description=unit.description,
        learning_context=unit.learning_context,
        status=unit.status,
        revision=unit.revision,
        revision_date=unit.revision_date,
        has_content=False,
        has_questions=False,
        has_exercises=False,
        has_video=False,
        has_infographic=False,
        has_presentation=False,
        created_at=unit.created_at,
        updated_at=unit.updated_at,
    )


# =============================================================================
# DELETE UNIT
# =============================================================================


@router.delete(
    "/{subject_id}/units/{unit_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete unit",
    description="Delete a unit from a subject. Engineer/Admin only.",
)
async def delete_unit(
    subject_id: str,
    unit_id: str,
    current_user: EngineerUser,
    subject_repo: Annotated[SubjectRepository, Depends(get_subject_repository)],
    unit_repo: Annotated[UnitRepository, Depends(get_unit_repository)],
) -> None:
    """Delete a unit and renumber remaining units."""
    # Verify subject exists
    subject = await subject_repo.get_by_id(subject_id)
    if not subject:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Subject not found",
        )

    # Check access control
    check_subject_access(subject, current_user)

    # Verify unit exists and belongs to subject
    unit = await unit_repo.get_by_id(unit_id)
    if not unit or unit.subject_id != subject_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Unit not found",
        )

    # Delete unit
    await unit_repo.delete_unit(unit_id)

# =============================================================================
# HU-009: CREATE SUBJECT
# =============================================================================


@router.post(
    "",
    response_model=SubjectResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create subject",
    description="Create a new subject with units. Engineer/Admin only.",
)
async def create_subject(
    data: SubjectCreate,
    current_user: EngineerUser,
    repo: Annotated[SubjectRepository, Depends(get_subject_repository)],
    career_repo: Annotated[CareerRepository, Depends(get_career_repository)],
) -> SubjectResponse:
    """
    Create a new subject with empty units.

    - **name**: Subject name
    - **code**: Code unique within career/period
    - **career_id**: Parent career ID
    - **num_units**: Number of units (1-20)
    - **num_partials**: Number of partial exams
    - **num_globals**: Number of global exams
    - **year**: Academic year (optional)
    - **semester**: Semester 1 or 2 (optional)
    - **responsible**: Responsible person (optional)
    - **description**: Description (optional)
    """
    # Verify career exists
    career = await career_repo.get_with_relations(data.career_id)
    if not career:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Career not found",
        )

    # Check if code exists in career/period
    existing = await repo.get_by_code_in_career(
        data.code,
        data.career_id,
        data.year,
        data.semester,
    )
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Subject code already exists in this career/period",
        )

    # Create subject with units
    subject_data = data.model_dump(exclude={'num_units'})
    subject_data["created_by"] = current_user.id
    subject_data["status"] = SubjectStatus.DRAFT

    subject = await repo.create_subject(subject_data)
    subject = await repo.get_with_relations(subject.id)

    return SubjectResponse(
        id=subject.id,
        name=subject.name,
        code=subject.code,
        career_id=subject.career_id,
        career_name=career.name,
        faculty_name=career.faculty.name if career.faculty else None,
        university_name=career.faculty.university.name
        if career.faculty and career.faculty.university
        else None,
        num_units=len(subject.units) if subject.units else 0,
        num_partials=subject.num_partials,
        num_globals=subject.num_globals,
        year=subject.year,
        semester=subject.semester,
        responsible=subject.responsible,
        description=subject.description,
        master_prompt=subject.master_prompt,
        status=subject.status,
        moodle_course_id=subject.moodle_course_id,
        moodle_course_url=subject.moodle_course_url,
        units_completed=0,
        created_by=subject.created_by,
        created_at=subject.created_at,
        updated_at=subject.updated_at,
    )


# =============================================================================
# UPDATE SUBJECT
# =============================================================================


@router.put(
    "/{subject_id}",
    response_model=SubjectResponse,
    summary="Update subject",
    description="Update subject metadata. Engineer/Admin only.",
)
async def update_subject(
    subject_id: str,
    data: SubjectUpdate,
    _current_user: EngineerUser,
    repo: Annotated[SubjectRepository, Depends(get_subject_repository)],
) -> SubjectResponse:
    """Update subject metadata (not units or prompt)."""
    subject = await repo.get_with_relations(subject_id)
    if not subject:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Subject not found",
        )

    # Check code uniqueness if changing
    if data.code and data.code.upper() != subject.code.upper():
        existing = await repo.get_by_code_in_career(
            data.code,
            subject.career_id,
            subject.year,
            subject.semester,
            exclude_id=subject_id,
        )
        if existing:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Subject code already exists in this career/period",
            )

    update_data = data.model_dump(exclude_unset=True)
    await repo.update(subject, update_data)
    subject = await repo.get_with_relations(subject_id)

    units_completed = sum(
        1 for u in subject.units if u.status in [UnitStatus.CONTENT_READY, UnitStatus.COMPLETE]
    )

    return SubjectResponse(
        id=subject.id,
        name=subject.name,
        code=subject.code,
        career_id=subject.career_id,
        career_name=subject.career.name if subject.career else None,
        faculty_name=subject.career.faculty.name
        if subject.career and subject.career.faculty
        else None,
        university_name=subject.career.faculty.university.name
        if subject.career and subject.career.faculty and subject.career.faculty.university
        else None,
        num_units=len(subject.units) if subject.units else 0,
        num_partials=subject.num_partials,
        num_globals=subject.num_globals,
        year=subject.year,
        semester=subject.semester,
        responsible=subject.responsible,
        description=subject.description,
        master_prompt=subject.master_prompt,
        status=subject.status,
        moodle_course_id=subject.moodle_course_id,
        moodle_course_url=subject.moodle_course_url,
        units_completed=units_completed,
        created_by=subject.created_by,
        created_at=subject.created_at,
        updated_at=subject.updated_at,
    )


# =============================================================================
# HU-011: UPDATE SUBJECT PROMPT
# =============================================================================


@router.put(
    "/{subject_id}/prompt",
    response_model=SubjectResponse,
    summary="Update subject prompt",
    description="Define or update the master prompt for content generation.",
)
@router.patch(
    "/{subject_id}/master-prompt",
    response_model=SubjectResponse,
    summary="Update subject master prompt",
    description="Define or update the master prompt for content generation (frontend alias).",
)
async def update_subject_prompt(
    subject_id: str,
    data: SubjectPromptUpdate,
    _current_user: EngineerUser,
    repo: Annotated[SubjectRepository, Depends(get_subject_repository)],
) -> SubjectResponse:
    """
    Define or update the master prompt for a subject.

    - **master_prompt**: Detailed prompt describing the subject (min 100 chars)

    This changes the subject status to 'prompt_defined' and enables content generation.
    """
    subject = await repo.get_with_relations(subject_id)
    if not subject:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Subject not found",
        )

    # Only allow prompt update in certain states
    if subject.status not in [SubjectStatus.DRAFT, SubjectStatus.PROMPT_DEFINED]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Cannot update prompt when status is '{subject.status}'",
        )

    await repo.update_prompt(subject, data.master_prompt)
    subject = await repo.get_with_relations(subject_id)

    units_completed = sum(
        1 for u in subject.units if u.status in [UnitStatus.CONTENT_READY, UnitStatus.COMPLETE]
    )

    return SubjectResponse(
        id=subject.id,
        name=subject.name,
        code=subject.code,
        career_id=subject.career_id,
        career_name=subject.career.name if subject.career else None,
        faculty_name=subject.career.faculty.name
        if subject.career and subject.career.faculty
        else None,
        university_name=subject.career.faculty.university.name
        if subject.career and subject.career.faculty and subject.career.faculty.university
        else None,
        num_units=len(subject.units) if subject.units else 0,
        num_partials=subject.num_partials,
        num_globals=subject.num_globals,
        year=subject.year,
        semester=subject.semester,
        responsible=subject.responsible,
        description=subject.description,
        master_prompt=subject.master_prompt,
        status=subject.status,
        moodle_course_id=subject.moodle_course_id,
        moodle_course_url=subject.moodle_course_url,
        units_completed=units_completed,
        created_by=subject.created_by,
        created_at=subject.created_at,
        updated_at=subject.updated_at,
    )


# =============================================================================
# DELETE SUBJECT
# =============================================================================


@router.delete(
    "/{subject_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete subject",
    description="Delete a subject and all its units/content. Engineer/Admin only.",
)
async def delete_subject(
    subject_id: str,
    _current_user: EngineerUser,
    repo: Annotated[SubjectRepository, Depends(get_subject_repository)],
) -> None:
    """Delete subject (cascades to units, content, questions, resources)."""
    subject = await repo.get_by_id(subject_id)
    if not subject:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Subject not found",
        )

    # Prevent deletion if published to Moodle
    if subject.moodle_course_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot delete subject that is published to Moodle",
        )

    await repo.delete(subject)


# =============================================================================
# REORDER UNITS
# =============================================================================


@router.put(
    "/{subject_id}/units/reorder",
    response_model=list[UnitResponse],
    summary="Reorder subject units",
    description="Change the order of units within a subject.",
)
async def reorder_units(
    subject_id: str,
    data: UnitsReorderRequest,
    _current_user: EngineerUser,
    subject_repo: Annotated[SubjectRepository, Depends(get_subject_repository)],
    unit_repo: Annotated[UnitRepository, Depends(get_unit_repository)],
) -> list[UnitResponse]:
    """
    Reorder units within a subject.

    - **unit_ids**: Ordered list of unit IDs representing the new order

    All unit IDs must belong to the specified subject.
    """
    # Verify subject exists
    subject = await subject_repo.get_with_relations(subject_id)
    if not subject:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Subject not found",
        )

    # Verify all units count matches
    if len(data.unit_ids) != subject.num_units:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Expected {subject.num_units} unit IDs, got {len(data.unit_ids)}",
        )

    # Check for duplicates
    if len(data.unit_ids) != len(set(data.unit_ids)):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Duplicate unit IDs in request",
        )

    try:
        units = await unit_repo.reorder_units(subject_id, data.unit_ids)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )

    return [
        UnitResponse(
            id=u.id,
            subject_id=u.subject_id,
            number=u.number,
            title=u.title,
            description=u.description,
            learning_context=u.learning_context,
            status=u.status,
            revision=u.revision,
            revision_date=u.revision_date,
            has_content=bool(u.content),
            has_questions=bool(u.question_bank),
            has_exercises=bool(u.exercise_bank),
            has_video=any(r.type == "video" for r in u.resources),
            has_infographic=any(r.type == "infographic" for r in u.resources),
            has_presentation=any(r.type == "presentation" for r in u.resources),
            created_at=u.created_at,
            updated_at=u.updated_at,
        )
        for u in units
    ]


# =============================================================================
# GENERATE CONTENT (Frontend alias route)
# =============================================================================


@router.post(
    "/{subject_id}/content/generate",
    response_model=GenerateContentResponse,
    status_code=status.HTTP_202_ACCEPTED,
    summary="Generate content for subject",
    description="Start content generation workflow for all units. Frontend alias for /content/subjects/{id}/generate.",
)
async def generate_subject_content_alias(
    subject_id: str,
    data: GenerateContentRequest,
    current_user: EngineerUser,
    subject_repo: Annotated[SubjectRepository, Depends(get_subject_repository)],
    workflow_repo: Annotated[WorkflowRepository, Depends(get_workflow_repository)],
) -> GenerateContentResponse:
    """
    Start content generation for a subject.

    This triggers an async workflow via n8n that:
    1. Uses the master prompt to generate content for each unit
    2. Converts content to PDF
    3. Uploads PDFs to Google Drive
    4. Calls back to update the database

    Requires subject to have a master_prompt defined.

    This is a frontend convenience alias for POST /content/subjects/{subject_id}/generate.
    """
    # Use pessimistic locking to prevent race condition
    # First check if subject exists with relations for validation
    subject = await subject_repo.get_with_relations(subject_id)
    if not subject:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Subject not found",
        )

    # Validate subject state
    if not subject.master_prompt:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Subject must have a master prompt defined",
        )

    # Acquire row lock and re-check status atomically
    locked_subject = await subject_repo.get_for_update(subject_id)
    if not locked_subject:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Subject not found",
        )

    if locked_subject.status == SubjectStatus.GENERATING:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Content generation already in progress",
        )

    # Update status to generating (within the same transaction with lock held)
    await subject_repo.update_status(locked_subject, SubjectStatus.GENERATING)

    # Create workflow record
    workflow = await workflow_repo.create({
        "subject_id": subject.id,
        "type": WorkflowType.CONTENT_GENERATION,
        "status": WorkflowStatus.PENDING,
        "created_by": current_user.id,
        "workflow_metadata": {
            "llm_provider": data.llm_provider,
            "llm_model": data.llm_model,
        },
    })

    # Dispatch Celery task
    generate_content_task.delay(
        subject_id=subject.id,
        workflow_id=workflow.id,
        llm_provider=data.llm_provider,
        llm_model=data.llm_model,
    )

    return GenerateContentResponse(
        workflow_id=workflow.id,
        message="Content generation started",
        estimated_time_minutes=subject.num_units * 2,  # ~2 min per unit
    )