"""University Endpoints - HU-006."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status

from app.api.deps import (
    AdminUser,
    CurrentUser,
    get_university_repository,
    get_faculty_repository,
    get_career_repository,
)
from app.infrastructure.repositories.academic_repository import (
    CareerRepository,
    FacultyRepository,
    UniversityRepository,
)
from app.schemas.academic import (
    CareerCreateNested,
    CareerListResponse,
    CareerResponse,
    CareerUpdateNested,
    FacultyCreateNested,
    FacultyListResponse,
    FacultyResponse,
    FacultyUpdateNested,
    UniversityCreate,
    UniversityListResponse,
    UniversityResponse,
    UniversityUpdate,
)
from app.schemas.base import PaginatedResponse

router = APIRouter()


# =============================================================================
# LIST UNIVERSITIES
# =============================================================================


@router.get(
    "",
    response_model=PaginatedResponse[UniversityListResponse],
    summary="List universities",
    description="Get paginated list of universities.",
)
async def list_universities(
    _current_user: CurrentUser,
    repo: Annotated[UniversityRepository, Depends(get_university_repository)],
    page: int = Query(default=1, ge=1),
    size: int = Query(default=20, ge=1, le=100),
    search: str | None = None,
) -> PaginatedResponse[UniversityListResponse]:
    """
    List all universities with pagination.

    - **page**: Page number (default 1)
    - **size**: Items per page (default 20, max 100)
    - **search**: Search in name or code (optional)
    """
    skip = (page - 1) * size
    universities, total = await repo.get_all_paginated(
        skip=skip,
        limit=size,
        search=search,
    )

    items = [
        UniversityListResponse(
            id=u.id,
            name=u.name,
            code=u.code,
            country=u.country,
            faculties_count=len(u.faculties),
        )
        for u in universities
    ]

    return PaginatedResponse.create(
        items=items,
        total=total,
        page=page,
        size=size,
    )


# =============================================================================
# GET UNIVERSITY BY ID
# =============================================================================


@router.get(
    "/{university_id}",
    response_model=UniversityResponse,
    summary="Get university",
    description="Get a specific university by ID.",
)
async def get_university(
    university_id: str,
    _current_user: CurrentUser,
    repo: Annotated[UniversityRepository, Depends(get_university_repository)],
) -> UniversityResponse:
    """Get university by ID."""
    university = await repo.get_with_faculties(university_id)
    if not university:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="University not found",
        )
    return UniversityResponse(
        id=university.id,
        name=university.name,
        code=university.code,
        country=university.country,
        logo_url=university.logo_url,
        description=university.description,
        faculties_count=len(university.faculties),
        created_at=university.created_at,
        updated_at=university.updated_at,
    )


# =============================================================================
# CREATE UNIVERSITY (Admin Only)
# =============================================================================


@router.post(
    "",
    response_model=UniversityResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create university",
    description="Create a new university. Admin only.",
)
async def create_university(
    data: UniversityCreate,
    _current_user: AdminUser,
    repo: Annotated[UniversityRepository, Depends(get_university_repository)],
) -> UniversityResponse:
    """
    Create a new university.

    - **name**: University name
    - **code**: Unique code (uppercase letters, numbers, hyphens)
    - **country**: Country (optional)
    - **logo_url**: Logo URL (optional)
    - **description**: Description (optional)
    """
    # Check if code exists
    if await repo.code_exists(data.code):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="University code already exists",
        )

    university = await repo.create(data.model_dump())
    return UniversityResponse(
        id=university.id,
        name=university.name,
        code=university.code,
        country=university.country,
        logo_url=university.logo_url,
        description=university.description,
        faculties_count=0,
        created_at=university.created_at,
        updated_at=university.updated_at,
    )


# =============================================================================
# UPDATE UNIVERSITY (Admin Only)
# =============================================================================


@router.put(
    "/{university_id}",
    response_model=UniversityResponse,
    summary="Update university",
    description="Update an existing university. Admin only.",
)
async def update_university(
    university_id: str,
    data: UniversityUpdate,
    _current_user: AdminUser,
    repo: Annotated[UniversityRepository, Depends(get_university_repository)],
) -> UniversityResponse:
    """Update university."""
    university = await repo.get_with_faculties(university_id)
    if not university:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="University not found",
        )

    # Check code uniqueness if changing
    if data.code and data.code.upper() != university.code.upper():
        if await repo.code_exists(data.code, exclude_id=university_id):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="University code already exists",
            )

    update_data = data.model_dump(exclude_unset=True)
    updated = await repo.update(university, update_data)

    return UniversityResponse(
        id=updated.id,
        name=updated.name,
        code=updated.code,
        country=updated.country,
        logo_url=updated.logo_url,
        description=updated.description,
        faculties_count=len(university.faculties),
        created_at=updated.created_at,
        updated_at=updated.updated_at,
    )


# =============================================================================
# DELETE UNIVERSITY (Admin Only)
# =============================================================================


@router.delete(
    "/{university_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete university",
    description="Delete a university. Admin only. Must have no faculties.",
)
async def delete_university(
    university_id: str,
    _current_user: AdminUser,
    repo: Annotated[UniversityRepository, Depends(get_university_repository)],
) -> None:
    """Delete university. Must have no associated faculties."""
    university = await repo.get_with_faculties(university_id)
    if not university:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="University not found",
        )

    if university.faculties:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot delete university with associated faculties. Delete faculties first.",
        )

    await repo.delete(university)


# =============================================================================
# GET FACULTIES BY UNIVERSITY (Frontend convenience route)
# =============================================================================


@router.get(
    "/{university_id}/faculties",
    response_model=list[FacultyListResponse],
    summary="Get faculties by university",
    description="Get all faculties for a specific university.",
)
async def get_university_faculties(
    university_id: str,
    _current_user: CurrentUser,
    university_repo: Annotated[UniversityRepository, Depends(get_university_repository)],
    faculty_repo: Annotated[FacultyRepository, Depends(get_faculty_repository)],
) -> list[FacultyListResponse]:
    """
    Get all faculties belonging to a university.
    Convenience route for frontend: GET /universities/{id}/faculties
    """
    # Verify university exists
    university = await university_repo.get_by_id(university_id)
    if not university:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="University not found",
        )

    faculties = await faculty_repo.get_by_university(university_id)
    return [
        FacultyListResponse(
            id=f.id,
            name=f.name,
            code=f.code,
            university_id=f.university_id,
            careers_count=len(f.careers) if hasattr(f, "careers") and f.careers else 0,
        )
        for f in faculties
    ]


# =============================================================================
# GET SINGLE FACULTY
# =============================================================================


@router.get(
    "/{university_id}/faculties/{faculty_id}",
    response_model=FacultyResponse,
    summary="Get faculty",
    description="Get a specific faculty by ID.",
)
async def get_faculty(
    university_id: str,
    faculty_id: str,
    _current_user: CurrentUser,
    university_repo: Annotated[UniversityRepository, Depends(get_university_repository)],
    faculty_repo: Annotated[FacultyRepository, Depends(get_faculty_repository)],
) -> FacultyResponse:
    """Get faculty by ID."""
    # Verify university exists
    university = await university_repo.get_by_id(university_id)
    if not university:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="University not found",
        )

    faculty = await faculty_repo.get_with_relations(faculty_id)
    if not faculty or faculty.university_id != university_id:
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
        careers_count=len(faculty.careers) if faculty.careers else 0,
        created_at=faculty.created_at,
        updated_at=faculty.updated_at,
    )


# =============================================================================
# CREATE FACULTY (Admin Only)
# =============================================================================


@router.post(
    "/{university_id}/faculties",
    response_model=FacultyResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create faculty",
    description="Create a new faculty for a university. Admin only.",
)
async def create_faculty(
    university_id: str,
    data: FacultyCreateNested,
    _current_user: AdminUser,
    university_repo: Annotated[UniversityRepository, Depends(get_university_repository)],
    faculty_repo: Annotated[FacultyRepository, Depends(get_faculty_repository)],
) -> FacultyResponse:
    """Create a new faculty within a university."""
    # Verify university exists
    university = await university_repo.get_by_id(university_id)
    if not university:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="University not found",
        )

    # Check if code exists within university
    if await faculty_repo.code_exists_in_university(data.code, university_id):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Faculty code already exists in this university",
        )

    faculty_data = data.model_dump()
    faculty_data["university_id"] = university_id
    faculty = await faculty_repo.create(faculty_data)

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
    "/{university_id}/faculties/{faculty_id}",
    response_model=FacultyResponse,
    summary="Update faculty",
    description="Update an existing faculty. Admin only.",
)
async def update_faculty(
    university_id: str,
    faculty_id: str,
    data: FacultyUpdateNested,
    _current_user: AdminUser,
    university_repo: Annotated[UniversityRepository, Depends(get_university_repository)],
    faculty_repo: Annotated[FacultyRepository, Depends(get_faculty_repository)],
) -> FacultyResponse:
    """Update faculty."""
    # Verify university exists
    university = await university_repo.get_by_id(university_id)
    if not university:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="University not found",
        )

    faculty = await faculty_repo.get_with_relations(faculty_id)
    if not faculty or faculty.university_id != university_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Faculty not found",
        )

    # Check code uniqueness if changing
    if data.code and data.code.upper() != faculty.code.upper():
        if await faculty_repo.code_exists_in_university(
            data.code, university_id, exclude_id=faculty_id
        ):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Faculty code already exists in this university",
            )

    update_data = data.model_dump(exclude_unset=True)
    updated = await faculty_repo.update(faculty, update_data)

    return FacultyResponse(
        id=updated.id,
        name=updated.name,
        code=updated.code,
        university_id=updated.university_id,
        university_name=university.name,
        description=updated.description,
        careers_count=len(faculty.careers) if faculty.careers else 0,
        created_at=updated.created_at,
        updated_at=updated.updated_at,
    )


# =============================================================================
# DELETE FACULTY (Admin Only)
# =============================================================================


@router.delete(
    "/{university_id}/faculties/{faculty_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete faculty",
    description="Delete a faculty. Admin only. Must have no careers.",
)
async def delete_faculty(
    university_id: str,
    faculty_id: str,
    _current_user: AdminUser,
    university_repo: Annotated[UniversityRepository, Depends(get_university_repository)],
    faculty_repo: Annotated[FacultyRepository, Depends(get_faculty_repository)],
) -> None:
    """Delete faculty. Must have no associated careers."""
    # Verify university exists
    university = await university_repo.get_by_id(university_id)
    if not university:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="University not found",
        )

    faculty = await faculty_repo.get_with_relations(faculty_id)
    if not faculty or faculty.university_id != university_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Faculty not found",
        )

    if faculty.careers:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot delete faculty with associated careers. Delete careers first.",
        )

    await faculty_repo.delete(faculty)

# =============================================================================
# GET CAREERS BY FACULTY
# =============================================================================


@router.get(
    "/{university_id}/faculties/{faculty_id}/careers",
    response_model=list[CareerListResponse],
    summary="Get careers by faculty",
    description="Get all careers for a specific faculty.",
)
async def get_faculty_careers(
    university_id: str,
    faculty_id: str,
    _current_user: CurrentUser,
    university_repo: Annotated[UniversityRepository, Depends(get_university_repository)],
    faculty_repo: Annotated[FacultyRepository, Depends(get_faculty_repository)],
    career_repo: Annotated[CareerRepository, Depends(get_career_repository)],
) -> list[CareerListResponse]:
    """Get all careers belonging to a faculty."""
    # Verify university exists
    university = await university_repo.get_by_id(university_id)
    if not university:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="University not found",
        )

    # Verify faculty exists and belongs to university
    faculty = await faculty_repo.get_with_relations(faculty_id)
    if not faculty or faculty.university_id != university_id:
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
            faculty_name=faculty.name,
            university_name=university.name,
            duration_years=c.duration_years,
            subjects_count=len(c.subjects) if hasattr(c, "subjects") and c.subjects else 0,
        )
        for c in careers
    ]


# =============================================================================
# GET SINGLE CAREER
# =============================================================================


@router.get(
    "/{university_id}/faculties/{faculty_id}/careers/{career_id}",
    response_model=CareerResponse,
    summary="Get career",
    description="Get a specific career by ID.",
)
async def get_career(
    university_id: str,
    faculty_id: str,
    career_id: str,
    _current_user: CurrentUser,
    university_repo: Annotated[UniversityRepository, Depends(get_university_repository)],
    faculty_repo: Annotated[FacultyRepository, Depends(get_faculty_repository)],
    career_repo: Annotated[CareerRepository, Depends(get_career_repository)],
) -> CareerResponse:
    """Get career by ID."""
    # Verify university exists
    university = await university_repo.get_by_id(university_id)
    if not university:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="University not found",
        )

    # Verify faculty exists and belongs to university
    faculty = await faculty_repo.get_with_relations(faculty_id)
    if not faculty or faculty.university_id != university_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Faculty not found",
        )

    career = await career_repo.get_with_relations(career_id)
    if not career or career.faculty_id != faculty_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Career not found",
        )

    return CareerResponse(
        id=career.id,
        name=career.name,
        code=career.code,
        faculty_id=career.faculty_id,
        faculty_name=faculty.name,
        university_name=university.name,
        duration_years=career.duration_years,
        description=career.description,
        subjects_count=len(career.subjects) if career.subjects else 0,
        created_at=career.created_at,
        updated_at=career.updated_at,
    )


# =============================================================================
# CREATE CAREER (Admin Only)
# =============================================================================


@router.post(
    "/{university_id}/faculties/{faculty_id}/careers",
    response_model=CareerResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create career",
    description="Create a new career for a faculty. Admin only.",
)
async def create_career(
    university_id: str,
    faculty_id: str,
    data: CareerCreateNested,
    _current_user: AdminUser,
    university_repo: Annotated[UniversityRepository, Depends(get_university_repository)],
    faculty_repo: Annotated[FacultyRepository, Depends(get_faculty_repository)],
    career_repo: Annotated[CareerRepository, Depends(get_career_repository)],
) -> CareerResponse:
    """Create a new career within a faculty."""
    # Verify university exists
    university = await university_repo.get_by_id(university_id)
    if not university:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="University not found",
        )

    # Verify faculty exists and belongs to university
    faculty = await faculty_repo.get_with_relations(faculty_id)
    if not faculty or faculty.university_id != university_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Faculty not found",
        )

    # Check if code exists within faculty
    if await career_repo.code_exists_in_faculty(data.code, faculty_id):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Career code already exists in this faculty",
        )

    career_data = data.model_dump()
    career_data["faculty_id"] = faculty_id
    career = await career_repo.create(career_data)

    return CareerResponse(
        id=career.id,
        name=career.name,
        code=career.code,
        faculty_id=career.faculty_id,
        faculty_name=faculty.name,
        university_name=university.name,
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
    "/{university_id}/faculties/{faculty_id}/careers/{career_id}",
    response_model=CareerResponse,
    summary="Update career",
    description="Update an existing career. Admin only.",
)
async def update_career(
    university_id: str,
    faculty_id: str,
    career_id: str,
    data: CareerUpdateNested,
    _current_user: AdminUser,
    university_repo: Annotated[UniversityRepository, Depends(get_university_repository)],
    faculty_repo: Annotated[FacultyRepository, Depends(get_faculty_repository)],
    career_repo: Annotated[CareerRepository, Depends(get_career_repository)],
) -> CareerResponse:
    """Update career."""
    # Verify university exists
    university = await university_repo.get_by_id(university_id)
    if not university:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="University not found",
        )

    # Verify faculty exists and belongs to university
    faculty = await faculty_repo.get_with_relations(faculty_id)
    if not faculty or faculty.university_id != university_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Faculty not found",
        )

    career = await career_repo.get_with_relations(career_id)
    if not career or career.faculty_id != faculty_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Career not found",
        )

    # Check code uniqueness if changing
    if data.code and data.code.upper() != career.code.upper():
        if await career_repo.code_exists_in_faculty(
            data.code, faculty_id, exclude_id=career_id
        ):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Career code already exists in this faculty",
            )

    update_data = data.model_dump(exclude_unset=True)
    updated = await career_repo.update(career, update_data)

    return CareerResponse(
        id=updated.id,
        name=updated.name,
        code=updated.code,
        faculty_id=updated.faculty_id,
        faculty_name=faculty.name,
        university_name=university.name,
        duration_years=updated.duration_years,
        description=updated.description,
        subjects_count=len(career.subjects) if career.subjects else 0,
        created_at=updated.created_at,
        updated_at=updated.updated_at,
    )


# =============================================================================
# DELETE CAREER (Admin Only)
# =============================================================================


@router.delete(
    "/{university_id}/faculties/{faculty_id}/careers/{career_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete career",
    description="Delete a career. Admin only. Must have no subjects.",
)
async def delete_career(
    university_id: str,
    faculty_id: str,
    career_id: str,
    _current_user: AdminUser,
    university_repo: Annotated[UniversityRepository, Depends(get_university_repository)],
    faculty_repo: Annotated[FacultyRepository, Depends(get_faculty_repository)],
    career_repo: Annotated[CareerRepository, Depends(get_career_repository)],
) -> None:
    """Delete career. Must have no associated subjects."""
    # Verify university exists
    university = await university_repo.get_by_id(university_id)
    if not university:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="University not found",
        )

    # Verify faculty exists and belongs to university
    faculty = await faculty_repo.get_with_relations(faculty_id)
    if not faculty or faculty.university_id != university_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Faculty not found",
        )

    career = await career_repo.get_with_relations(career_id)
    if not career or career.faculty_id != faculty_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Career not found",
        )

    if career.subjects:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot delete career with associated subjects. Delete subjects first.",
        )

    await career_repo.delete(career)
