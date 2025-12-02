"""Faculty Endpoints - HU-007."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status

from app.api.deps import (
    AdminUser,
    CurrentUser,
    get_faculty_repository,
    get_university_repository,
    get_career_repository,
)
from app.infrastructure.repositories.academic_repository import (
    CareerRepository,
    FacultyRepository,
    UniversityRepository,
)
from app.schemas.academic import (
    CareerListResponse,
    FacultyCreate,
    FacultyListResponse,
    FacultyResponse,
    FacultyUpdate,
)
from app.schemas.base import PaginatedResponse

router = APIRouter()


# =============================================================================
# LIST FACULTIES
# =============================================================================


@router.get(
    "",
    response_model=PaginatedResponse[FacultyListResponse],
    summary="List faculties",
    description="Get paginated list of faculties.",
)
async def list_faculties(
    _current_user: CurrentUser,
    repo: Annotated[FacultyRepository, Depends(get_faculty_repository)],
    page: int = Query(default=1, ge=1),
    size: int = Query(default=20, ge=1, le=100),
    search: str | None = None,
    university_id: str | None = None,
) -> PaginatedResponse[FacultyListResponse]:
    """
    List all faculties with pagination.

    - **page**: Page number (default 1)
    - **size**: Items per page (default 20, max 100)
    - **search**: Search in name or code (optional)
    - **university_id**: Filter by university (optional)
    """
    skip = (page - 1) * size
    faculties, total = await repo.get_all_paginated(
        skip=skip,
        limit=size,
        search=search,
        university_id=university_id,
    )

    items = [
        FacultyListResponse(
            id=f.id,
            name=f.name,
            code=f.code,
            university_id=f.university_id,
            university_name=f.university.name if f.university else None,
            careers_count=len(f.careers),
        )
        for f in faculties
    ]

    return PaginatedResponse.create(
        items=items,
        total=total,
        page=page,
        size=size,
    )


# =============================================================================
# GET FACULTY BY ID
# =============================================================================


@router.get(
    "/{faculty_id}",
    response_model=FacultyResponse,
    summary="Get faculty",
    description="Get a specific faculty by ID.",
)
async def get_faculty(
    faculty_id: str,
    _current_user: CurrentUser,
    repo: Annotated[FacultyRepository, Depends(get_faculty_repository)],
) -> FacultyResponse:
    """Get faculty by ID."""
    faculty = await repo.get_with_relations(faculty_id)
    if not faculty:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Faculty not found",
        )
    return FacultyResponse(
        id=faculty.id,
        name=faculty.name,
        code=faculty.code,
        university_id=faculty.university_id,
        university_name=faculty.university.name if faculty.university else None,
        description=faculty.description,
        careers_count=len(faculty.careers),
        created_at=faculty.created_at,
        updated_at=faculty.updated_at,
    )


# =============================================================================
# GET FACULTIES BY UNIVERSITY
# =============================================================================


@router.get(
    "/university/{university_id}",
    response_model=PaginatedResponse[FacultyListResponse],
    summary="List faculties by university",
    description="Get paginated list of faculties for a specific university.",
)
async def list_faculties_by_university(
    university_id: str,
    _current_user: CurrentUser,
    repo: Annotated[FacultyRepository, Depends(get_faculty_repository)],
    uni_repo: Annotated[UniversityRepository, Depends(get_university_repository)],
    page: int = Query(default=1, ge=1),
    size: int = Query(default=20, ge=1, le=100),
    search: str | None = None,
) -> PaginatedResponse[FacultyListResponse]:
    """List all faculties for a university."""
    # Verify university exists
    if not await uni_repo.exists(university_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="University not found",
        )

    skip = (page - 1) * size
    faculties, total = await repo.get_by_university_paginated(
        university_id,
        skip=skip,
        limit=size,
        search=search,
    )

    items = [
        FacultyListResponse(
            id=f.id,
            name=f.name,
            code=f.code,
            university_id=f.university_id,
            university_name=f.university.name if f.university else None,
            careers_count=len(f.careers),
        )
        for f in faculties
    ]

    return PaginatedResponse.create(
        items=items,
        total=total,
        page=page,
        size=size,
    )


# =============================================================================
# CREATE FACULTY (Admin Only)
# =============================================================================


@router.post(
    "",
    response_model=FacultyResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create faculty",
    description="Create a new faculty. Admin only.",
)
async def create_faculty(
    data: FacultyCreate,
    _current_user: AdminUser,
    repo: Annotated[FacultyRepository, Depends(get_faculty_repository)],
    uni_repo: Annotated[UniversityRepository, Depends(get_university_repository)],
) -> FacultyResponse:
    """
    Create a new faculty.

    - **name**: Faculty name
    - **code**: Code unique within university
    - **university_id**: Parent university ID
    - **description**: Description (optional)
    """
    # Verify university exists
    university = await uni_repo.get_by_id(data.university_id)
    if not university:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="University not found",
        )

    # Check if code exists in university
    if await repo.code_exists_in_university(data.code, data.university_id):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Faculty code already exists in this university",
        )

    faculty = await repo.create(data.model_dump())

    return FacultyResponse(
        id=faculty.id,
        name=faculty.name,
        code=faculty.code,
        university_id=faculty.university_id,
        university_name=university.name,
        description=faculty.description,
        careers_count=0,
        created_at=faculty.created_at,
        updated_at=faculty.updated_at,
    )


# =============================================================================
# UPDATE FACULTY (Admin Only)
# =============================================================================


@router.put(
    "/{faculty_id}",
    response_model=FacultyResponse,
    summary="Update faculty",
    description="Update an existing faculty. Admin only.",
)
async def update_faculty(
    faculty_id: str,
    data: FacultyUpdate,
    _current_user: AdminUser,
    repo: Annotated[FacultyRepository, Depends(get_faculty_repository)],
    uni_repo: Annotated[UniversityRepository, Depends(get_university_repository)],
) -> FacultyResponse:
    """Update faculty."""
    faculty = await repo.get_with_relations(faculty_id)
    if not faculty:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Faculty not found",
        )

    # If changing university, verify it exists
    target_university_id = data.university_id or faculty.university_id
    if data.university_id and data.university_id != faculty.university_id:
        if not await uni_repo.exists(data.university_id):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Target university not found",
            )

    # Check code uniqueness if changing
    if data.code and data.code.upper() != faculty.code.upper():
        if await repo.code_exists_in_university(
            data.code, target_university_id, exclude_id=faculty_id
        ):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Faculty code already exists in the university",
            )

    update_data = data.model_dump(exclude_unset=True)
    updated = await repo.update(faculty, update_data)
    updated_faculty = await repo.get_with_relations(faculty_id)

    return FacultyResponse(
        id=updated.id,
        name=updated.name,
        code=updated.code,
        university_id=updated.university_id,
        university_name=updated_faculty.university.name if updated_faculty and updated_faculty.university else None,
        description=updated.description,
        careers_count=len(faculty.careers),
        created_at=updated.created_at,
        updated_at=updated.updated_at,
    )


# =============================================================================
# DELETE FACULTY (Admin Only)
# =============================================================================


@router.delete(
    "/{faculty_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete faculty",
    description="Delete a faculty. Admin only. Must have no careers.",
)
async def delete_faculty(
    faculty_id: str,
    _current_user: AdminUser,
    repo: Annotated[FacultyRepository, Depends(get_faculty_repository)],
) -> None:
    """Delete faculty. Must have no associated careers."""
    faculty = await repo.get_with_relations(faculty_id)
    if not faculty:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Faculty not found",
        )

    if faculty.careers:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot delete faculty with associated careers. Delete careers first.",
        )

    await repo.delete(faculty)


# =============================================================================
# GET CAREERS BY FACULTY (Frontend convenience route)
# =============================================================================


@router.get(
    "/{faculty_id}/careers",
    response_model=list[CareerListResponse],
    summary="Get careers by faculty",
    description="Get all careers for a specific faculty.",
)
async def get_faculty_careers(
    faculty_id: str,
    _current_user: CurrentUser,
    faculty_repo: Annotated[FacultyRepository, Depends(get_faculty_repository)],
    career_repo: Annotated[CareerRepository, Depends(get_career_repository)],
) -> list[CareerListResponse]:
    """
    Get all careers belonging to a faculty.
    Convenience route for frontend: GET /faculties/{id}/careers
    """
    # Verify faculty exists
    faculty = await faculty_repo.get_by_id(faculty_id)
    if not faculty:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Faculty not found",
        )

    careers = await career_repo.get_by_faculty(faculty_id)
    return [
        CareerListResponse(
            id=c.id,
            name=c.name,
            code=c.code,
            faculty_id=c.faculty_id,
            subjects_count=len(c.subjects) if hasattr(c, "subjects") and c.subjects else 0,
        )
        for c in careers
    ]