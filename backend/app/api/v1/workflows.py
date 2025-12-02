"""Workflow Endpoints - HU-019."""

import logging
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status

from app.api.deps import CurrentUser, EngineerUser, get_workflow_repository
from app.domain.entities.workflow import WorkflowStatus, WorkflowType
from app.infrastructure.celery.tasks.content_tasks import generate_content_task
from app.infrastructure.celery.tasks.moodle_tasks import build_moodle_course_task
from app.infrastructure.celery.tasks.question_tasks import generate_questions_task
from app.infrastructure.repositories.workflow_repository import WorkflowRepository
from app.schemas.base import PaginatedResponse
from app.schemas.workflow import (
    WorkflowDetailResponse,
    WorkflowResponse,
    WorkflowStatusResponse,
)

logger = logging.getLogger(__name__)

router = APIRouter()


# =============================================================================
# LIST WORKFLOWS
# =============================================================================


@router.get(
    "",
    response_model=PaginatedResponse[WorkflowResponse],
    summary="List workflows",
    description="Get paginated list of workflow executions.",
)
async def list_workflows(
    _current_user: CurrentUser,
    repo: Annotated[WorkflowRepository, Depends(get_workflow_repository)],
    page: int = Query(default=1, ge=1),
    size: int = Query(default=20, ge=1, le=100),
    subject_id: str | None = None,
    workflow_type: WorkflowType | None = None,
    workflow_status: WorkflowStatus | None = None,
) -> PaginatedResponse[WorkflowResponse]:
    """
    List all workflows with pagination.

    - **page**: Page number
    - **size**: Items per page
    - **subject_id**: Filter by subject (optional)
    - **workflow_type**: Filter by type (optional)
    - **workflow_status**: Filter by status (optional)
    """
    skip = (page - 1) * size
    workflows, total = await repo.get_all_paginated(
        skip=skip,
        limit=size,
        subject_id=subject_id,
        workflow_type=workflow_type,
        workflow_status=workflow_status,
    )

    items = [WorkflowResponse.model_validate(w) for w in workflows]

    return PaginatedResponse.create(
        items=items,
        total=total,
        page=page,
        size=size,
    )


# =============================================================================
# GET WORKFLOW BY ID
# =============================================================================


@router.get(
    "/{workflow_id}",
    response_model=WorkflowDetailResponse,
    summary="Get workflow detail",
    description="Get detailed information about a workflow execution.",
)
async def get_workflow(
    workflow_id: str,
    _current_user: CurrentUser,
    repo: Annotated[WorkflowRepository, Depends(get_workflow_repository)],
) -> WorkflowDetailResponse:
    """Get workflow by ID with full details."""
    workflow = await repo.get_with_relations(workflow_id)
    if not workflow:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Workflow not found",
        )

    return WorkflowDetailResponse(
        id=workflow.id,
        subject_id=workflow.subject_id,
        type=workflow.type,
        status=workflow.status,
        started_at=workflow.started_at,
        completed_at=workflow.completed_at,
        progress_percent=workflow.progress_percent,
        error_message=workflow.error_message,
        retry_count=workflow.retry_count,
        created_at=workflow.created_at,
        metadata=workflow.workflow_metadata,
        n8n_execution_id=workflow.n8n_execution_id,
        subject_name=workflow.subject.name if workflow.subject else None,
    )


# =============================================================================
# GET WORKFLOW STATUS (Polling)
# =============================================================================


@router.get(
    "/{workflow_id}/status",
    response_model=WorkflowStatusResponse,
    summary="Get workflow status",
    description="Get current status of a workflow (for polling).",
)
async def get_workflow_status(
    workflow_id: str,
    _current_user: CurrentUser,
    repo: Annotated[WorkflowRepository, Depends(get_workflow_repository)],
) -> WorkflowStatusResponse:
    """Get workflow status for polling."""
    workflow = await repo.get_by_id(workflow_id)
    if not workflow:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Workflow not found",
        )

    return WorkflowStatusResponse(
        id=workflow.id,
        status=workflow.status,
        progress_percent=workflow.progress_percent,
        error_message=workflow.error_message,
        is_in_progress=workflow.is_in_progress,
        can_retry=workflow.can_retry,
    )


# =============================================================================
# CANCEL WORKFLOW
# =============================================================================


@router.post(
    "/{workflow_id}/cancel",
    response_model=WorkflowStatusResponse,
    summary="Cancel workflow",
    description="Cancel a running workflow.",
)
async def cancel_workflow(
    workflow_id: str,
    _current_user: EngineerUser,
    repo: Annotated[WorkflowRepository, Depends(get_workflow_repository)],
) -> WorkflowStatusResponse:
    """Cancel a running workflow."""
    workflow = await repo.get_by_id(workflow_id)
    if not workflow:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Workflow not found",
        )

    if not workflow.is_in_progress:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Workflow is not in progress",
        )

    # Update status
    await repo.update_status(workflow, WorkflowStatus.CANCELLED)

    # Note: Celery task cancellation would require storing the task_id
    # and using celery.control.revoke(task_id, terminate=True)
    # For n8n, would need to call n8n API to cancel the execution
    logger.info(f"Workflow {workflow_id} cancelled by user")

    return WorkflowStatusResponse(
        id=workflow.id,
        status=workflow.status,
        progress_percent=workflow.progress_percent,
        error_message=workflow.error_message,
        is_in_progress=False,
        can_retry=False,
    )


# =============================================================================
# RETRY WORKFLOW
# =============================================================================


@router.post(
    "/{workflow_id}/retry",
    response_model=WorkflowStatusResponse,
    summary="Retry workflow",
    description="Retry a failed workflow.",
)
async def retry_workflow(
    workflow_id: str,
    _current_user: EngineerUser,
    repo: Annotated[WorkflowRepository, Depends(get_workflow_repository)],
) -> WorkflowStatusResponse:
    """Retry a failed workflow."""
    workflow = await repo.get_by_id(workflow_id)
    if not workflow:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Workflow not found",
        )

    if not workflow.can_retry:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Workflow cannot be retried",
        )

    # Reset for retry
    await repo.prepare_for_retry(workflow)

    # Dispatch Celery task based on workflow type
    metadata = workflow.workflow_metadata or {}

    if workflow.type == WorkflowType.CONTENT_GENERATION:
        generate_content_task.delay(
            subject_id=workflow.subject_id,
            workflow_id=workflow.id,
            llm_provider=metadata.get("llm_provider"),
            llm_model=metadata.get("llm_model"),
        )
        logger.info(f"Retrying content generation workflow {workflow_id}")

    elif workflow.type == WorkflowType.QUESTION_GENERATION:
        generate_questions_task.delay(
            unit_id=metadata.get("unit_id"),
            workflow_id=workflow.id,
            config=metadata.get("config", {}),
        )
        logger.info(f"Retrying question generation workflow {workflow_id}")

    elif workflow.type == WorkflowType.MOODLE_BUILD:
        build_moodle_course_task.delay(
            subject_id=workflow.subject_id,
            workflow_id=workflow.id,
            config=metadata,
        )
        logger.info(f"Retrying moodle build workflow {workflow_id}")

    return WorkflowStatusResponse(
        id=workflow.id,
        status=workflow.status,
        progress_percent=0,
        error_message=None,
        is_in_progress=True,
        can_retry=False,
    )