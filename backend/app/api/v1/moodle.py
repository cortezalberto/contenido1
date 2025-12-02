"""Moodle Integration Endpoints - HU-018."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status

from app.api.deps import (
    EngineerUser,
    get_subject_repository,
    get_workflow_repository,
)
from app.domain.entities.subject import SubjectStatus
from app.domain.entities.workflow import WorkflowStatus, WorkflowType
from app.infrastructure.celery.tasks.moodle_tasks import build_moodle_course_task
from app.infrastructure.repositories.subject_repository import SubjectRepository
from app.infrastructure.repositories.workflow_repository import WorkflowRepository
from app.schemas.workflow import (
    BuildMoodleRequest,
    BuildMoodleResponse,
    MoodleStatusResponse,
)

router = APIRouter()


# =============================================================================
# HU-018: BUILD MOODLE COURSE
# =============================================================================


@router.post(
    "/subjects/{subject_id}/build",
    response_model=BuildMoodleResponse,
    status_code=status.HTTP_202_ACCEPTED,
    summary="Build Moodle course",
    description="Start building a Moodle course from subject content.",
)
async def build_moodle_course(
    subject_id: str,
    data: BuildMoodleRequest,
    current_user: EngineerUser,
    subject_repo: Annotated[SubjectRepository, Depends(get_subject_repository)],
    workflow_repo: Annotated[WorkflowRepository, Depends(get_workflow_repository)],
) -> BuildMoodleResponse:
    """
    Build a complete Moodle course from subject content.

    - **course_category_id**: Moodle category ID (optional)
    - **template_id**: Course template to use (optional)
    - **update_existing**: If true, update existing course instead of creating new

    This triggers an async workflow via n8n that:
    1. Creates/updates the course in Moodle
    2. Creates sections for each unit
    3. Adds page resources with content links
    4. Imports question banks
    5. Optionally creates quizzes
    """
    subject = await subject_repo.get_with_relations(subject_id)
    if not subject:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Subject not found",
        )

    # Validate subject state
    if subject.status not in [
        SubjectStatus.CONTENT_READY,
        SubjectStatus.QUESTIONS_READY,
        SubjectStatus.READY,
        SubjectStatus.PUBLISHED,  # Allow re-publish
    ]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Subject must have content ready. Current status: {subject.status}",
        )

    # Check if already has Moodle course
    if subject.moodle_course_id and not data.update_existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Subject already has a Moodle course. Use update_existing=true to update.",
        )

    # Create workflow record
    workflow = await workflow_repo.create({
        "subject_id": subject.id,
        "type": WorkflowType.MOODLE_BUILD,
        "status": WorkflowStatus.PENDING,
        "created_by": current_user.id,
        "workflow_metadata": {
            "course_category_id": data.course_category_id,
            "template_id": data.template_id,
            "update_existing": data.update_existing,
        },
    })

    # Dispatch Celery task
    build_moodle_course_task.delay(
        subject_id=subject.id,
        workflow_id=workflow.id,
        config=data.model_dump(),
    )

    return BuildMoodleResponse(
        workflow_id=workflow.id,
        message="Moodle course build started",
    )


# =============================================================================
# GET MOODLE STATUS
# =============================================================================


@router.get(
    "/subjects/{subject_id}/status",
    response_model=MoodleStatusResponse,
    summary="Get Moodle course status",
    description="Get the status of a subject's Moodle course.",
)
async def get_moodle_status(
    subject_id: str,
    _current_user: EngineerUser,
    subject_repo: Annotated[SubjectRepository, Depends(get_subject_repository)],
    workflow_repo: Annotated[WorkflowRepository, Depends(get_workflow_repository)],
) -> MoodleStatusResponse:
    """Get Moodle course status for a subject."""
    subject = await subject_repo.get_with_relations(subject_id)
    if not subject:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Subject not found",
        )

    # Get last moodle build workflow
    workflows = await workflow_repo.get_by_subject(subject_id)
    moodle_workflows = [w for w in workflows if w.type == WorkflowType.MOODLE_BUILD]
    last_build = moodle_workflows[0] if moodle_workflows else None

    # Determine build status
    if subject.moodle_course_id:
        build_status = "built"
    elif last_build and last_build.is_in_progress:
        build_status = "building"
    elif last_build and last_build.status == WorkflowStatus.FAILED:
        build_status = "failed"
    else:
        build_status = "not_built"

    # Get sections info
    sections = []
    for unit in subject.units:
        sections.append({
            "unit_number": unit.number,
            "unit_title": unit.title,
            "has_content": bool(unit.content),
            "has_questions": bool(unit.question_bank),
            "status": unit.status,
        })

    return MoodleStatusResponse(
        subject_id=subject.id,
        moodle_course_id=subject.moodle_course_id,
        moodle_course_url=subject.moodle_course_url,
        build_status=build_status,
        last_build_at=last_build.completed_at if last_build else None,
        last_build_workflow_id=last_build.id if last_build else None,
        sections=sections,
    )