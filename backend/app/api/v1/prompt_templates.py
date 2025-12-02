"""Prompt Template Endpoints - criterios2 implementation."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status

from app.api.deps import (
    CurrentUser,
    EngineerUser,
    get_prompt_template_repository,
)
from app.infrastructure.repositories.subject_repository import PromptTemplateRepository
from app.schemas.unit_profile import (
    PromptTemplateCreate,
    PromptTemplateResponse,
    PromptTemplateUpdate,
)

router = APIRouter()


# =============================================================================
# LIST PROMPT TEMPLATES
# =============================================================================


@router.get(
    "",
    response_model=list[PromptTemplateResponse],
    summary="List prompt templates",
    description="List prompt templates filtered by scope (global, career, subject).",
)
async def list_prompt_templates(
    _current_user: CurrentUser,
    repo: Annotated[PromptTemplateRepository, Depends(get_prompt_template_repository)],
    subject_id: str | None = Query(None, description="Filter by subject ID"),
    career_id: str | None = Query(None, description="Filter by career ID"),
    include_global: bool = Query(True, description="Include global templates"),
) -> list[PromptTemplateResponse]:
    """List prompt templates with optional scope filtering."""
    templates = await repo.get_all_for_scope(
        subject_id=subject_id,
        career_id=career_id,
        include_global=include_global,
    )
    return [PromptTemplateResponse.model_validate(t) for t in templates]


# =============================================================================
# GET GLOBAL TEMPLATES
# =============================================================================


@router.get(
    "/global",
    response_model=list[PromptTemplateResponse],
    summary="List global templates",
    description="List all global prompt templates available for any subject.",
)
async def list_global_templates(
    _current_user: CurrentUser,
    repo: Annotated[PromptTemplateRepository, Depends(get_prompt_template_repository)],
) -> list[PromptTemplateResponse]:
    """List all global prompt templates."""
    templates = await repo.get_global_templates()
    return [PromptTemplateResponse.model_validate(t) for t in templates]


# =============================================================================
# GET SINGLE TEMPLATE
# =============================================================================


@router.get(
    "/{template_id}",
    response_model=PromptTemplateResponse,
    summary="Get prompt template",
    description="Get a single prompt template by ID.",
)
async def get_prompt_template(
    template_id: str,
    _current_user: CurrentUser,
    repo: Annotated[PromptTemplateRepository, Depends(get_prompt_template_repository)],
) -> PromptTemplateResponse:
    """Get a prompt template by ID."""
    template = await repo.get(template_id)
    if not template:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Template not found",
        )
    return PromptTemplateResponse.model_validate(template)


# =============================================================================
# CREATE TEMPLATE
# =============================================================================


@router.post(
    "",
    response_model=PromptTemplateResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create prompt template",
    description="Create a new prompt template.",
)
async def create_prompt_template(
    data: PromptTemplateCreate,
    current_user: EngineerUser,
    repo: Annotated[PromptTemplateRepository, Depends(get_prompt_template_repository)],
) -> PromptTemplateResponse:
    """Create a new prompt template."""
    template_data = data.model_dump(exclude_unset=True)
    template_data["created_by"] = current_user.id

    # Validate scope: must have at least one of subject_id, career_id, or is_global
    if not data.is_global and not data.subject_id and not data.career_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Template must be global or have a subject_id or career_id",
        )

    template = await repo.create(template_data)
    return PromptTemplateResponse.model_validate(template)


# =============================================================================
# UPDATE TEMPLATE
# =============================================================================


@router.put(
    "/{template_id}",
    response_model=PromptTemplateResponse,
    summary="Update prompt template",
    description="Update an existing prompt template.",
)
async def update_prompt_template(
    template_id: str,
    data: PromptTemplateUpdate,
    _current_user: EngineerUser,
    repo: Annotated[PromptTemplateRepository, Depends(get_prompt_template_repository)],
) -> PromptTemplateResponse:
    """Update a prompt template."""
    template = await repo.get(template_id)
    if not template:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Template not found",
        )

    update_data = data.model_dump(exclude_unset=True)
    if update_data:
        await repo.update(template, update_data)
        template = await repo.get(template_id)

    return PromptTemplateResponse.model_validate(template)


# =============================================================================
# DELETE TEMPLATE
# =============================================================================


@router.delete(
    "/{template_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete prompt template",
    description="Delete a prompt template.",
)
async def delete_prompt_template(
    template_id: str,
    _current_user: EngineerUser,
    repo: Annotated[PromptTemplateRepository, Depends(get_prompt_template_repository)],
) -> None:
    """Delete a prompt template."""
    template = await repo.get(template_id)
    if not template:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Template not found",
        )

    await repo.delete(template_id)