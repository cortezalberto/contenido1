"""Content Generation Endpoints - HU-012, HU-013."""

import re
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status

from app.api.deps import (
    EngineerUser,
    get_subject_repository,
    get_unit_repository,
    get_content_repository,
    get_workflow_repository,
)
from app.domain.entities.subject import SubjectStatus
from app.domain.entities.workflow import WorkflowStatus, WorkflowType
from app.infrastructure.celery.tasks.content_tasks import (
    generate_content_task,
    regenerate_pdf_task,
    regenerate_unit_content_task,
)
from app.infrastructure.repositories.subject_repository import (
    ContentRepository,
    SubjectRepository,
    UnitRepository,
)
from app.infrastructure.repositories.workflow_repository import WorkflowRepository
from app.schemas.subject import ContentResponse, ContentUpdate
from app.schemas.workflow import GenerateContentRequest, GenerateContentResponse

router = APIRouter()


# =============================================================================
# HU-012: GENERATE CONTENT FOR SUBJECT
# =============================================================================


@router.post(
    "/subjects/{subject_id}/generate",
    response_model=GenerateContentResponse,
    status_code=status.HTTP_202_ACCEPTED,
    summary="Generate content for subject",
    description="Start content generation workflow for all units of a subject.",
)
async def generate_subject_content(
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
    """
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

    if subject.status == SubjectStatus.GENERATING:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Content generation already in progress",
        )

    # Update status to generating
    await subject_repo.update_status(subject, SubjectStatus.GENERATING)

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


# =============================================================================
# HU-013: UPDATE CONTENT
# =============================================================================


@router.put(
    "/units/{unit_id}",
    response_model=ContentResponse,
    summary="Update unit content",
    description="Edit generated content for a unit.",
)
async def update_unit_content(
    unit_id: str,
    data: ContentUpdate,
    _current_user: EngineerUser,
    unit_repo: Annotated[UnitRepository, Depends(get_unit_repository)],
    content_repo: Annotated[ContentRepository, Depends(get_content_repository)],
) -> ContentResponse:
    """
    Update content for a unit.

    - **html_content**: Updated HTML content
    - **markdown_content**: Updated Markdown content
    - **regenerate_pdf**: If true, regenerate PDF from updated content

    Note: PDF regeneration is async and may take a few seconds.
    """
    unit = await unit_repo.get_with_relations(unit_id)
    if not unit:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Unit not found",
        )

    content = await content_repo.get_by_unit(unit_id)
    if not content:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Content not generated yet",
        )

    update_data = data.model_dump(exclude_unset=True, exclude={"regenerate_pdf"})

    # Update word count if content changed
    if data.html_content:
        # Simple word count from HTML (strip tags)
        text = re.sub(r"<[^>]+>", "", data.html_content)
        update_data["word_count"] = len(text.split())

    content = await content_repo.create_or_update(unit_id, update_data)

    if data.regenerate_pdf:
        # Trigger async PDF regeneration
        regenerate_pdf_task.delay(unit_id)

    return ContentResponse.model_validate(content)


# =============================================================================
# GENERATE CONTENT FOR SINGLE UNIT
# =============================================================================


@router.post(
    "/units/{unit_id}/generate",
    response_model=GenerateContentResponse,
    status_code=status.HTTP_202_ACCEPTED,
    summary="Generate content for unit",
    description="Generate content for a single unit.",
)
async def generate_unit_content(
    unit_id: str,
    current_user: EngineerUser,
    unit_repo: Annotated[UnitRepository, Depends(get_unit_repository)],
    content_repo: Annotated[ContentRepository, Depends(get_content_repository)],
    workflow_repo: Annotated[WorkflowRepository, Depends(get_workflow_repository)],
    additional_context: str | None = None,
) -> GenerateContentResponse:
    """
    Generate content for a single unit.

    - **additional_context**: Additional context for content generation (optional)
    """
    unit = await unit_repo.get_with_relations(unit_id)
    if not unit:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Unit not found",
        )

    # Check if content already exists
    existing_content = await content_repo.get_by_unit(unit_id)
    if existing_content:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Content already exists. Use regenerate endpoint instead.",
        )

    # Validate subject has master prompt
    if not unit.subject or not unit.subject.master_prompt:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Subject must have a master prompt defined",
        )

    # Create workflow record
    workflow = await workflow_repo.create({
        "subject_id": unit.subject_id,
        "type": WorkflowType.CONTENT_GENERATION,
        "status": WorkflowStatus.PENDING,
        "created_by": current_user.id,
        "workflow_metadata": {
            "unit_id": unit_id,
            "additional_context": additional_context,
        },
    })

    # Dispatch Celery task
    regenerate_unit_content_task.delay(
        unit_id=unit_id,
        workflow_id=workflow.id,
        custom_prompt=additional_context,
    )

    return GenerateContentResponse(
        workflow_id=workflow.id,
        message=f"Content generation started for unit {unit.number}",
        estimated_time_minutes=2,
    )


# =============================================================================
# REGENERATE CONTENT FOR SINGLE UNIT
# =============================================================================


@router.post(
    "/units/{unit_id}/regenerate",
    response_model=GenerateContentResponse,
    status_code=status.HTTP_202_ACCEPTED,
    summary="Regenerate content for unit",
    description="Regenerate content for a single unit.",
)
async def regenerate_unit_content(
    unit_id: str,
    current_user: EngineerUser,
    unit_repo: Annotated[UnitRepository, Depends(get_unit_repository)],
    workflow_repo: Annotated[WorkflowRepository, Depends(get_workflow_repository)],
    custom_prompt: str | None = None,
) -> GenerateContentResponse:
    """
    Regenerate content for a single unit.

    - **custom_prompt**: Additional instructions for this specific unit (optional)

    This preserves the previous content in history before replacing.
    """
    unit = await unit_repo.get_with_relations(unit_id)
    if not unit:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Unit not found",
        )

    # Create workflow record
    workflow = await workflow_repo.create({
        "subject_id": unit.subject_id,
        "type": WorkflowType.CONTENT_GENERATION,
        "status": WorkflowStatus.PENDING,
        "created_by": current_user.id,
        "workflow_metadata": {
            "unit_id": unit_id,
            "custom_prompt": custom_prompt,
            "regeneration": True,
        },
    })

    # Dispatch Celery task
    regenerate_unit_content_task.delay(
        unit_id=unit_id,
        workflow_id=workflow.id,
        custom_prompt=custom_prompt,
    )

    return GenerateContentResponse(
        workflow_id=workflow.id,
        message=f"Content regeneration started for unit {unit.number}",
        estimated_time_minutes=2,
    )