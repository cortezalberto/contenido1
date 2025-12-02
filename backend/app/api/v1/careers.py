"""Career Endpoints - HU-008."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status

from app.api.deps import (
    AdminUser,
    CurrentUser,
    get_career_repository,
    get_faculty_repository,
)
from app.infrastructure.repositories.academic_repository import (
    CareerRepository,
    FacultyRepository,
)
from app.schemas.academic import (
    CareerCreate,
    CareerListResponse,
    CareerResponse,
    CareerUpdate,
)
from app.schemas.base import PaginatedResponse

router = APIRouter()


# =============================================================================
# LIST CAREERS
# =============================================================================


@router.get(
    "",
    response_model=PaginatedResponse[CareerListResponse],
    summary="List careers",
    description="Get paginated list of careers.",
)
async def list_careers(
    _current_user: CurrentUser,
    repo: Annotated[CareerRepository, Depends(get_career_repository)],
    page: int = Query(default=1, ge=1),
    size: int = Query(default=20, ge=1, le=100),
    search: str | None = None,
    faculty_id: str | None = None,
    university_id: str | None = None,
) -> PaginatedResponse[CareerListResponse]:
    """
    List all careers with pagination.

    - **page**: Page number (default 1)
    - **size**: Items per page (default 20, max 100)
    - **search**: Search in name or code (optional)
    - **faculty_id**: Filter by faculty (optional)
    - **university_id**: Filter by university (optional)
    """
    skip = (page - 1) * size
    careers, total = await repo.get_all_paginated(
        skip=skip,
        limit=size,
        search=search,
        faculty_id=faculty_id,
        university_id=university_id,
    )

    items = [
        CareerListResponse(
            id=c.id,
            name=c.name,
            code=c.code,
            faculty_id=c.faculty_id,
            faculty_name=c.faculty.name if c.faculty else None,
            university_name=c.faculty.university.name
            if c.faculty and c.faculty.university
            else None,
            duration_years=c.duration_years,
            subjects_count=len(c.subjects),
        )
        for c in careers
    ]

    return PaginatedResponse.create(
        items=items,
        total=total,
        page=page,
        size=size,
    )


# =============================================================================
# GET CAREER BY ID
# =============================================================================


@router.get(
    "/{career_id}",
    response_model=CareerResponse,
    summary="Get career",
    description="Get a specific career by ID.",
)
async def get_career(
    career_id: str,
    _current_user: CurrentUser,
    repo: Annotated[CareerRepository, Depends(get_career_repository)],
) -> CareerResponse:
    """Get career by ID."""
    career = await repo.get_with_relations(career_id)
    if not career:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Career not found",
        )
    return CareerResponse(
        id=career.id,
        name=career.name,
        code=career.code,
        faculty_id=career.faculty_id,
        faculty_name=career.faculty.name if career.faculty else None,
        university_name=career.faculty.university.name
        if career.faculty and career.faculty.university
        else None,
        duration_years=career.duration_years,
        description=career.description,
        subjects_count=len(career.subjects),
        created_at=career.created_at,
        updated_at=career.updated_at,
    )


# =============================================================================
# GET CAREERS BY FACULTY
# =============================================================================


@router.get(
    "/faculty/{faculty_id}",
    response_model=PaginatedResponse[CareerListResponse],
    summary="List careers by faculty",
    description="Get paginated list of careers for a specific faculty.",
)
async def list_careers_by_faculty(
    faculty_id: str,
    _current_user: CurrentUser,
    repo: Annotated[CareerRepository, Depends(get_career_repository)],
    fac_repo: Annotated[FacultyRepository, Depends(get_faculty_repository)],
    page: int = Query(default=1, ge=1),
    size: int = Query(default=20, ge=1, le=100),
    search: str | None = None,
) -> PaginatedResponse[CareerListResponse]:
    """List all careers for a faculty."""
    # Verify faculty exists
    if not await fac_repo.exists(faculty_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Faculty not found",
        )

    skip = (page - 1) * size
    careers, total = await repo.get_by_faculty_paginated(
        faculty_id,
        skip=skip,
        limit=size,
        search=search,
    )

    items = [
        CareerListResponse(
            id=c.id,
            name=c.name,
            code=c.code,
            faculty_id=c.faculty_id,
            faculty_name=c.faculty.name if c.faculty else None,
            university_name=c.faculty.university.name
            if c.faculty and c.faculty.university
            else None,
            duration_years=c.duration_years,
            subjects_count=len(c.subjects),
        )
        for c in careers
    ]

    return PaginatedResponse.create(
        items=items,
        total=total,
        page=page,
        size=size,
    )


# =============================================================================
# CREATE CAREER (Admin Only)
# =============================================================================


@router.post(
    "",
    response_model=CareerResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create career",
    description="Create a new career. Admin only.",
)
async def create_career(
    data: CareerCreate,
    _current_user: AdminUser,
    repo: Annotated[CareerRepository, Depends(get_career_repository)],
    fac_repo: Annotated[FacultyRepository, Depends(get_faculty_repository)],
) -> CareerResponse:
    """
    Create a new career.

    - **name**: Career name
    - **code**: Code unique within faculty
    - **faculty_id**: Parent faculty ID
    - **duration_years**: Duration in years (default 5)
    - **description**: Description (optional)
    """
    # Verify faculty exists
    faculty = await fac_repo.get_with_relations(data.faculty_id)
    if not faculty:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Faculty not found",
        )

    # Check if code exists in faculty
    if await repo.code_exists_in_faculty(data.code, data.faculty_id):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Career code already exists in this faculty",
        )

    career = await repo.create(data.model_dump())

    return CareerResponse(
        id=career.id,
        name=career.name,
        code=career.code,
        faculty_id=career.faculty_id,
        faculty_name=faculty.name,
        university_name=faculty.university.name if faculty.university else None,
        duration_years=career.duration_years,
        description=career.description,
        subjects_count=0,
        created_at=career.created_at,
        updated_at=career.updated_at,
    )


# =============================================================================
# UPDATE CAREER (Admin Only)
# =============================================================================


@router.put(
    "/{career_id}",
    response_model=CareerResponse,
    summary="Update career",
    description="Update an existing career. Admin only.",
)
async def update_career(
    career_id: str,
    data: CareerUpdate,
    _current_user: AdminUser,
    repo: Annotated[CareerRepository, Depends(get_career_repository)],
    fac_repo: Annotated[FacultyRepository, Depends(get_faculty_repository)],
) -> CareerResponse:
    """Update career."""
    career = await repo.get_with_relations(career_id)
    if not career:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Career not found",
        )

    # If changing faculty, verify it exists
    target_faculty_id = data.faculty_id or career.faculty_id
    if data.faculty_id and data.faculty_id != career.faculty_id:
        if not await fac_repo.exists(data.faculty_id):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Target faculty not found",
            )

    # Check code uniqueness if changing
    if data.code and data.code.upper() != career.code.upper():
        if await repo.code_exists_in_faculty(
            data.code, target_faculty_id, exclude_id=career_id
        ):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Career code already exists in the faculty",
            )

    update_data = data.model_dump(exclude_unset=True)
    updated = await repo.update(career, update_data)
    updated_career = await repo.get_with_relations(career_id)

    return CareerResponse(
        id=updated.id,
        name=updated.name,
        code=updated.code,
        faculty_id=updated.faculty_id,
        faculty_name=updated_career.faculty.name
        if updated_career and updated_career.faculty
        else None,
        university_name=updated_career.faculty.university.name
        if updated_career and updated_career.faculty and updated_career.faculty.university
        else None,
        duration_years=updated.duration_years,
        description=updated.description,
        subjects_count=len(career.subjects),
        created_at=updated.created_at,
        updated_at=updated.updated_at,
    )


# =============================================================================
# DELETE CAREER (Admin Only)
# =============================================================================


@router.delete(
    "/{career_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete career",
    description="Delete a career. Admin only. Must have no subjects.",
)
async def delete_career(
    career_id: str,
    _current_user: AdminUser,
    repo: Annotated[CareerRepository, Depends(get_career_repository)],
) -> None:
    """Delete career. Must have no associated subjects."""
    career = await repo.get_with_relations(career_id)
    if not career:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Career not found",
        )

    if career.subjects:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot delete career with associated subjects. Delete subjects first.",
        )

    await repo.delete(career)