"""Webhook Endpoints - Callbacks from n8n."""

import hashlib
import hmac
import logging
from datetime import datetime, timezone
from typing import Annotated

from fastapi import APIRouter, Depends, Header, HTTPException, Request, status

from app.api.deps import (
    get_db,
    get_workflow_repository,
    get_subject_repository,
    get_unit_repository,
    get_content_repository,
    get_question_bank_repository,
)
from app.config import settings
from app.domain.entities.subject import SubjectStatus, UnitStatus
from app.domain.entities.workflow import WorkflowStatus
from app.infrastructure.repositories.subject_repository import (
    ContentRepository,
    QuestionBankRepository,
    SubjectRepository,
    UnitRepository,
)
from app.infrastructure.repositories.workflow_repository import WorkflowRepository
from app.schemas.base import MessageResponse
from app.schemas.workflow import (
    N8NContentGeneratedCallback,
    N8NMoodleBuiltCallback,
    N8NQuestionsGeneratedCallback,
)

logger = logging.getLogger(__name__)

router = APIRouter()


async def verify_webhook_signature(
    request: Request,
    x_webhook_signature: Annotated[str | None, Header()] = None,
) -> None:
    """
    Verify the webhook signature from n8n.

    The signature is computed as HMAC-SHA256 of the request body using the webhook secret.
    n8n should send this in the X-Webhook-Signature header.
    """
    # SECURITY: Never skip signature validation in production
    if not settings.n8n_webhook_secret:
        if settings.app_env == "development" and settings.debug:
            logger.warning("Webhook secret not configured - DEVELOPMENT MODE ONLY")
            return
        logger.error("CRITICAL: Webhook secret not configured in production!")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Webhook configuration error",
        )

    if not x_webhook_signature:
        logger.error("Webhook request missing X-Webhook-Signature header")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing webhook signature",
        )

    # Get raw body
    body = await request.body()

    # Compute expected signature
    expected_signature = hmac.new(
        settings.n8n_webhook_secret.encode(),
        body,
        hashlib.sha256,
    ).hexdigest()

    # Compare signatures using constant-time comparison
    if not hmac.compare_digest(x_webhook_signature, expected_signature):
        logger.error("Webhook signature verification failed")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid webhook signature",
        )

    logger.info("Webhook signature verified successfully")


# =============================================================================
# CONTENT GENERATED CALLBACK
# =============================================================================


@router.post(
    "/n8n/content-generated",
    response_model=MessageResponse,
    summary="Content generated callback",
    description="Callback from n8n when content generation is complete.",
    dependencies=[Depends(verify_webhook_signature)],
)
async def content_generated_callback(
    data: N8NContentGeneratedCallback,
    workflow_repo: Annotated[WorkflowRepository, Depends(get_workflow_repository)],
    subject_repo: Annotated[SubjectRepository, Depends(get_subject_repository)],
    unit_repo: Annotated[UnitRepository, Depends(get_unit_repository)],
    content_repo: Annotated[ContentRepository, Depends(get_content_repository)],
) -> MessageResponse:
    """
    Callback from n8n when content generation completes.

    Payload:
    - workflow_id: Workflow that triggered this
    - status: "success", "partial", or "failed"
    - units: Array of generated unit content
    - errors: Array of errors if any
    """
    # Get workflow
    workflow = await workflow_repo.get_by_id(data.workflow_id)
    if not workflow:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Workflow not found",
        )

    # Get subject
    subject = await subject_repo.get_with_relations(workflow.subject_id)
    if not subject:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Subject not found",
        )

    # Process each unit's content
    units_updated = 0
    for unit_data in data.units:
        unit = await unit_repo.get_by_subject_and_number(
            subject.id, unit_data.get("number")
        )
        if unit:
            # Update unit title if provided
            if unit_data.get("title"):
                await unit_repo.update(unit, {"title": unit_data["title"]})

            # Create/update content
            await content_repo.create_or_update(
                unit.id,
                {
                    "html_content": unit_data.get("html_content"),
                    "pdf_url": unit_data.get("pdf_url"),
                    "drive_file_id": unit_data.get("drive_id"),
                    "word_count": len(unit_data.get("html_content", "").split()),
                    "generated_at": datetime.now(timezone.utc),
                },
            )

            # Update unit status
            await unit_repo.update_status(unit, UnitStatus.CONTENT_READY)
            units_updated += 1

    # Update workflow status
    if data.status == "success":
        await workflow_repo.update_status(workflow, WorkflowStatus.COMPLETED)
        await subject_repo.update_status(subject, SubjectStatus.CONTENT_READY)
    elif data.status == "partial":
        await workflow_repo.update_status(
            workflow,
            WorkflowStatus.PARTIAL,
            f"Partial completion: {units_updated}/{subject.num_units} units",
        )
        await subject_repo.update_status(subject, SubjectStatus.CONTENT_READY)
    else:
        error_msg = "; ".join(
            f"Unit {e.get('unit_number')}: {e.get('error_message')}"
            for e in data.errors
        )
        await workflow_repo.update_status(
            workflow, WorkflowStatus.FAILED, error_msg
        )
        await subject_repo.update_status(subject, SubjectStatus.GENERATION_FAILED)

    return MessageResponse(
        message=f"Content callback processed: {units_updated} units updated",
        detail=f"Status: {data.status}",
    )


# =============================================================================
# QUESTIONS GENERATED CALLBACK
# =============================================================================


@router.post(
    "/n8n/questions-generated",
    response_model=MessageResponse,
    summary="Questions generated callback",
    description="Callback from n8n when question generation is complete.",
    dependencies=[Depends(verify_webhook_signature)],
)
async def questions_generated_callback(
    data: N8NQuestionsGeneratedCallback,
    workflow_repo: Annotated[WorkflowRepository, Depends(get_workflow_repository)],
    unit_repo: Annotated[UnitRepository, Depends(get_unit_repository)],
    qb_repo: Annotated[QuestionBankRepository, Depends(get_question_bank_repository)],
) -> MessageResponse:
    """
    Callback from n8n when question generation completes.

    Payload:
    - workflow_id: Workflow that triggered this
    - unit_id: Unit for which questions were generated
    - status: "success" or "failed"
    - questions: Array of generated questions
    - gift_content: GIFT format string
    - gift_url: URL to GIFT file in Drive
    """
    # Get workflow
    workflow = await workflow_repo.get_by_id(data.workflow_id)
    if not workflow:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Workflow not found",
        )

    # Get unit
    unit = await unit_repo.get_by_id(data.unit_id)
    if not unit:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Unit not found",
        )

    if data.status == "success":
        # Create/update question bank
        await qb_repo.create_or_update(
            unit.id,
            {
                "questions": data.questions,
                "gift_content": data.gift_content,
                "gift_url": data.gift_url,
                "drive_file_id": data.drive_file_id,
                "total_questions": len(data.questions),
                "generated_at": datetime.now(timezone.utc),
            },
        )

        # Update unit status
        await unit_repo.update_status(unit, UnitStatus.QUESTIONS_READY)

        # Update workflow
        await workflow_repo.update_status(workflow, WorkflowStatus.COMPLETED)

        return MessageResponse(
            message=f"Questions callback processed: {len(data.questions)} questions saved",
        )
    else:
        await workflow_repo.update_status(
            workflow, WorkflowStatus.FAILED, data.error_message
        )
        return MessageResponse(
            message="Questions generation failed",
            detail=data.error_message,
        )


# =============================================================================
# MOODLE BUILT CALLBACK
# =============================================================================


@router.post(
    "/n8n/moodle-built",
    response_model=MessageResponse,
    summary="Moodle course built callback",
    description="Callback from n8n when Moodle course is built.",
    dependencies=[Depends(verify_webhook_signature)],
)
async def moodle_built_callback(
    data: N8NMoodleBuiltCallback,
    workflow_repo: Annotated[WorkflowRepository, Depends(get_workflow_repository)],
    subject_repo: Annotated[SubjectRepository, Depends(get_subject_repository)],
) -> MessageResponse:
    """
    Callback from n8n when Moodle course build completes.

    Payload:
    - workflow_id: Workflow that triggered this
    - status: "success", "partial", or "failed"
    - moodle_course_id: Moodle course ID
    - moodle_course_url: URL to the course
    - sections_created: Array of created sections
    - quizzes_imported: Array of imported quizzes
    - errors: Array of errors if any
    """
    # Get workflow
    workflow = await workflow_repo.get_with_relations(data.workflow_id)
    if not workflow:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Workflow not found",
        )

    # Get subject
    subject = await subject_repo.get_by_id(workflow.subject_id)
    if not subject:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Subject not found",
        )

    if data.status == "success":
        # Update subject with Moodle info
        await subject_repo.update(
            subject,
            {
                "moodle_course_id": data.moodle_course_id,
                "moodle_course_url": data.moodle_course_url,
                "status": SubjectStatus.PUBLISHED,
            },
        )

        await workflow_repo.update_status(workflow, WorkflowStatus.COMPLETED)

        return MessageResponse(
            message="Moodle course built successfully",
            detail=f"Course URL: {data.moodle_course_url}",
        )
    elif data.status == "partial":
        # Partial success
        await subject_repo.update(
            subject,
            {
                "moodle_course_id": data.moodle_course_id,
                "moodle_course_url": data.moodle_course_url,
            },
        )

        error_msg = "; ".join(
            f"{e.get('component')}: {e.get('error')}" for e in data.errors
        )
        await workflow_repo.update_status(workflow, WorkflowStatus.PARTIAL, error_msg)

        return MessageResponse(
            message="Moodle course partially built",
            detail=error_msg,
        )
    else:
        error_msg = "; ".join(
            f"{e.get('component')}: {e.get('error')}" for e in data.errors
        )
        await workflow_repo.update_status(workflow, WorkflowStatus.FAILED, error_msg)

        return MessageResponse(
            message="Moodle course build failed",
            detail=error_msg,
        )