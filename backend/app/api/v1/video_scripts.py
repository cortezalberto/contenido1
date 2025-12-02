"""Video Script Endpoints - criterios2 implementation."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status

from app.api.deps import (
    CurrentUser,
    EngineerUser,
    get_video_script_repository,
    get_unit_repository,
)
from app.infrastructure.repositories.subject_repository import (
    UnitRepository,
    VideoScriptRepository,
)
from app.schemas.unit_profile import (
    VideoScriptCreate,
    VideoScriptResponse,
    VideoScriptUpdate,
)

router = APIRouter()


# =============================================================================
# GET VIDEO SCRIPT
# =============================================================================


@router.get(
    "/units/{unit_id}/video-script",
    response_model=VideoScriptResponse,
    summary="Get video script",
    description="Get the generated video script for a unit.",
)
async def get_video_script(
    unit_id: str,
    _current_user: CurrentUser,
    unit_repo: Annotated[UnitRepository, Depends(get_unit_repository)],
    script_repo: Annotated[VideoScriptRepository, Depends(get_video_script_repository)],
) -> VideoScriptResponse:
    """Get the video script for a unit."""
    if not await unit_repo.exists(unit_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Unit not found",
        )

    script = await script_repo.get_by_unit(unit_id)
    if not script:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Video script not generated for this unit",
        )

    return VideoScriptResponse.model_validate(script)


# =============================================================================
# CREATE/UPDATE VIDEO SCRIPT
# =============================================================================


@router.put(
    "/units/{unit_id}/video-script",
    response_model=VideoScriptResponse,
    summary="Create or update video script",
    description="Create or update the video script for a unit.",
)
async def upsert_video_script(
    unit_id: str,
    data: VideoScriptCreate,
    _current_user: EngineerUser,
    unit_repo: Annotated[UnitRepository, Depends(get_unit_repository)],
    script_repo: Annotated[VideoScriptRepository, Depends(get_video_script_repository)],
) -> VideoScriptResponse:
    """Create or update the video script for a unit."""
    if not await unit_repo.exists(unit_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Unit not found",
        )

    script = await script_repo.create_or_update(
        unit_id=unit_id,
        data=data.model_dump(exclude_unset=True),
    )

    return VideoScriptResponse.model_validate(script)


# =============================================================================
# PATCH VIDEO SCRIPT
# =============================================================================


@router.patch(
    "/units/{unit_id}/video-script",
    response_model=VideoScriptResponse,
    summary="Partially update video script",
    description="Update specific fields of the video script for a unit.",
)
async def patch_video_script(
    unit_id: str,
    data: VideoScriptUpdate,
    _current_user: EngineerUser,
    unit_repo: Annotated[UnitRepository, Depends(get_unit_repository)],
    script_repo: Annotated[VideoScriptRepository, Depends(get_video_script_repository)],
) -> VideoScriptResponse:
    """Partially update the video script for a unit."""
    if not await unit_repo.exists(unit_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Unit not found",
        )

    script = await script_repo.get_by_unit(unit_id)
    if not script:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Video script not found. Use PUT to create.",
        )

    update_data = data.model_dump(exclude_unset=True)
    if update_data:
        script = await script_repo.create_or_update(unit_id=unit_id, data=update_data)

    return VideoScriptResponse.model_validate(script)


# =============================================================================
# DELETE VIDEO SCRIPT
# =============================================================================


@router.delete(
    "/units/{unit_id}/video-script",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete video script",
    description="Delete the video script for a unit.",
)
async def delete_video_script(
    unit_id: str,
    _current_user: EngineerUser,
    unit_repo: Annotated[UnitRepository, Depends(get_unit_repository)],
    script_repo: Annotated[VideoScriptRepository, Depends(get_video_script_repository)],
) -> None:
    """Delete the video script for a unit."""
    if not await unit_repo.exists(unit_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Unit not found",
        )

    script = await script_repo.get_by_unit(unit_id)
    if not script:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Video script not found",
        )

    await script_repo.delete(script.id)