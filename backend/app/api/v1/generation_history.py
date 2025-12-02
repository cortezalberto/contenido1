"""Generation History Endpoints - criterios2 implementation."""

from typing import Annotated, Literal

from fastapi import APIRouter, Depends, HTTPException, Query, status

from app.api.deps import (
    CurrentUser,
    EngineerUser,
    get_generation_history_repository,
    get_unit_repository,
)
from app.infrastructure.repositories.subject_repository import (
    GenerationHistoryRepository,
    UnitRepository,
)
from app.schemas.unit_profile import (
    GenerationHistoryCreate,
    GenerationHistoryResponse,
)

router = APIRouter()


# =============================================================================
# LIST GENERATION HISTORY FOR UNIT
# =============================================================================


@router.get(
    "/units/{unit_id}/history",
    response_model=list[GenerationHistoryResponse],
    summary="Get generation history",
    description="Get the generation history for a unit, optionally filtered by artifact type.",
)
async def get_generation_history(
    unit_id: str,
    _current_user: CurrentUser,
    unit_repo: Annotated[UnitRepository, Depends(get_unit_repository)],
    history_repo: Annotated[
        GenerationHistoryRepository, Depends(get_generation_history_repository)
    ],
    artifact_type: Literal["theory", "exercises", "mcq", "video_script"] | None = Query(
        None, description="Filter by artifact type"
    ),
) -> list[GenerationHistoryResponse]:
    """Get generation history for a unit."""
    if not await unit_repo.exists(unit_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Unit not found",
        )

    if artifact_type:
        entries = await history_repo.get_by_unit_and_type(unit_id, artifact_type)
    else:
        # Get all history for unit
        entries = []
        for atype in ["theory", "exercises", "mcq", "video_script"]:
            entries.extend(await history_repo.get_by_unit_and_type(unit_id, atype))

    return [GenerationHistoryResponse.model_validate(e) for e in entries]


# =============================================================================
# GET OFFICIAL VERSION
# =============================================================================


@router.get(
    "/units/{unit_id}/history/{artifact_type}/official",
    response_model=GenerationHistoryResponse,
    summary="Get official version",
    description="Get the official (published) version of an artifact.",
)
async def get_official_version(
    unit_id: str,
    artifact_type: Literal["theory", "exercises", "mcq", "video_script"],
    _current_user: CurrentUser,
    unit_repo: Annotated[UnitRepository, Depends(get_unit_repository)],
    history_repo: Annotated[
        GenerationHistoryRepository, Depends(get_generation_history_repository)
    ],
) -> GenerationHistoryResponse:
    """Get the official version of an artifact type for a unit."""
    if not await unit_repo.exists(unit_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Unit not found",
        )

    official = await history_repo.get_official(unit_id, artifact_type)
    if not official:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No official {artifact_type} version found",
        )

    return GenerationHistoryResponse.model_validate(official)


# =============================================================================
# GET SINGLE HISTORY ENTRY
# =============================================================================


@router.get(
    "/history/{history_id}",
    response_model=GenerationHistoryResponse,
    summary="Get history entry",
    description="Get a specific generation history entry by ID.",
)
async def get_history_entry(
    history_id: str,
    _current_user: CurrentUser,
    history_repo: Annotated[
        GenerationHistoryRepository, Depends(get_generation_history_repository)
    ],
) -> GenerationHistoryResponse:
    """Get a specific history entry."""
    entry = await history_repo.get(history_id)
    if not entry:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="History entry not found",
        )

    return GenerationHistoryResponse.model_validate(entry)


# =============================================================================
# CREATE HISTORY ENTRY
# =============================================================================


@router.post(
    "/units/{unit_id}/history",
    response_model=GenerationHistoryResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create history entry",
    description="Record a new generation in history.",
)
async def create_history_entry(
    unit_id: str,
    data: GenerationHistoryCreate,
    current_user: EngineerUser,
    unit_repo: Annotated[UnitRepository, Depends(get_unit_repository)],
    history_repo: Annotated[
        GenerationHistoryRepository, Depends(get_generation_history_repository)
    ],
) -> GenerationHistoryResponse:
    """Record a new generation in history."""
    if not await unit_repo.exists(unit_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Unit not found",
        )

    entry = await history_repo.create_entry(
        unit_id=unit_id,
        artifact_type=data.artifact_type,
        content_snapshot=data.content_snapshot,
        llm_provider=data.llm_provider,
        llm_model=data.llm_model,
        parameters_used=data.parameters_used,
        prompt_used=data.prompt_used,
        generated_by=current_user.id,
    )

    return GenerationHistoryResponse.model_validate(entry)


# =============================================================================
# MARK AS OFFICIAL
# =============================================================================


@router.post(
    "/history/{history_id}/mark-official",
    response_model=GenerationHistoryResponse,
    summary="Mark as official",
    description="Mark a history entry as the official version for its artifact type.",
)
async def mark_as_official(
    history_id: str,
    _current_user: EngineerUser,
    history_repo: Annotated[
        GenerationHistoryRepository, Depends(get_generation_history_repository)
    ],
) -> GenerationHistoryResponse:
    """Mark a history entry as official."""
    entry = await history_repo.mark_as_official(history_id)
    if not entry:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="History entry not found",
        )

    return GenerationHistoryResponse.model_validate(entry)


# =============================================================================
# DELETE HISTORY ENTRY
# =============================================================================


@router.delete(
    "/history/{history_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete history entry",
    description="Delete a generation history entry.",
)
async def delete_history_entry(
    history_id: str,
    _current_user: EngineerUser,
    history_repo: Annotated[
        GenerationHistoryRepository, Depends(get_generation_history_repository)
    ],
) -> None:
    """Delete a history entry."""
    entry = await history_repo.get(history_id)
    if not entry:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="History entry not found",
        )

    if entry.is_official:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot delete official version. Mark another as official first.",
        )

    await history_repo.delete(history_id)