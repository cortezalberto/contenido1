"""Unit Profile Endpoints - criterios2 implementation."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status

from app.api.deps import (
    CurrentUser,
    EngineerUser,
    get_unit_profile_repository,
    get_unit_repository,
)
from app.infrastructure.repositories.subject_repository import (
    UnitProfileRepository,
    UnitRepository,
)
from app.schemas.unit_profile import (
    UnitProfileCreate,
    UnitProfileResponse,
    UnitProfileUpdate,
)

router = APIRouter()


# =============================================================================
# GET UNIT PROFILE
# =============================================================================


@router.get(
    "/units/{unit_id}/profile",
    response_model=UnitProfileResponse,
    summary="Get unit profile",
    description="Get the AI generation profile for a unit.",
)
async def get_unit_profile(
    unit_id: str,
    _current_user: CurrentUser,
    unit_repo: Annotated[UnitRepository, Depends(get_unit_repository)],
    profile_repo: Annotated[UnitProfileRepository, Depends(get_unit_profile_repository)],
) -> UnitProfileResponse:
    """Get the generation profile for a unit."""
    if not await unit_repo.exists(unit_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Unit not found",
        )

    profile = await profile_repo.get_by_unit(unit_id)
    if not profile:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Profile not configured for this unit",
        )

    return UnitProfileResponse.model_validate(profile)


# =============================================================================
# CREATE/UPDATE UNIT PROFILE
# =============================================================================


@router.put(
    "/units/{unit_id}/profile",
    response_model=UnitProfileResponse,
    summary="Create or update unit profile",
    description="Create or update the AI generation profile for a unit.",
)
async def upsert_unit_profile(
    unit_id: str,
    data: UnitProfileCreate,
    _current_user: EngineerUser,
    unit_repo: Annotated[UnitRepository, Depends(get_unit_repository)],
    profile_repo: Annotated[UnitProfileRepository, Depends(get_unit_profile_repository)],
) -> UnitProfileResponse:
    """Create or update the generation profile for a unit."""
    if not await unit_repo.exists(unit_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Unit not found",
        )

    profile = await profile_repo.create_or_update(
        unit_id=unit_id,
        data=data.model_dump(exclude_unset=True),
    )

    return UnitProfileResponse.model_validate(profile)


# =============================================================================
# PATCH UNIT PROFILE
# =============================================================================


@router.patch(
    "/units/{unit_id}/profile",
    response_model=UnitProfileResponse,
    summary="Partially update unit profile",
    description="Update specific fields of the AI generation profile for a unit.",
)
async def patch_unit_profile(
    unit_id: str,
    data: UnitProfileUpdate,
    _current_user: EngineerUser,
    unit_repo: Annotated[UnitRepository, Depends(get_unit_repository)],
    profile_repo: Annotated[UnitProfileRepository, Depends(get_unit_profile_repository)],
) -> UnitProfileResponse:
    """Partially update the generation profile for a unit."""
    if not await unit_repo.exists(unit_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Unit not found",
        )

    profile = await profile_repo.get_by_unit(unit_id)
    if not profile:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Profile not configured for this unit. Use PUT to create.",
        )

    update_data = data.model_dump(exclude_unset=True)
    if update_data:
        profile = await profile_repo.create_or_update(unit_id=unit_id, data=update_data)

    return UnitProfileResponse.model_validate(profile)


# =============================================================================
# DELETE UNIT PROFILE
# =============================================================================


@router.delete(
    "/units/{unit_id}/profile",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete unit profile",
    description="Delete the AI generation profile for a unit.",
)
async def delete_unit_profile(
    unit_id: str,
    _current_user: EngineerUser,
    unit_repo: Annotated[UnitRepository, Depends(get_unit_repository)],
    profile_repo: Annotated[UnitProfileRepository, Depends(get_unit_profile_repository)],
) -> None:
    """Delete the generation profile for a unit."""
    if not await unit_repo.exists(unit_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Unit not found",
        )

    profile = await profile_repo.get_by_unit(unit_id)
    if not profile:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Profile not found",
        )

    await profile_repo.delete(profile.id)