"""Question Generation Endpoints - HU-014."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status

from app.api.deps import (
    EngineerUser,
    get_unit_repository,
    get_question_bank_repository,
    get_workflow_repository,
    get_subject_repository,
)
from app.domain.entities.workflow import WorkflowStatus, WorkflowType
from app.infrastructure.celery.tasks.question_tasks import (
    generate_questions_task,
    regenerate_gift_task,
)
from app.infrastructure.repositories.subject_repository import (
    QuestionBankRepository,
    SubjectRepository,
    UnitRepository,
)
from app.infrastructure.repositories.workflow_repository import WorkflowRepository
from app.schemas.subject import QuestionBankResponse, QuestionResponse, QuestionUpdate
from app.schemas.workflow import (
    BulkGenerateQuestionsResponse,
    GenerateQuestionsRequest,
    GenerateQuestionsResponse,
)

router = APIRouter()


# =============================================================================
# HU-014: GENERATE QUESTIONS FOR UNIT
# =============================================================================


@router.post(
    "/units/{unit_id}/generate",
    response_model=GenerateQuestionsResponse,
    status_code=status.HTTP_202_ACCEPTED,
    summary="Generate questions for unit",
    description="Start question generation workflow for a unit.",
)
async def generate_unit_questions(
    unit_id: str,
    data: GenerateQuestionsRequest,
    current_user: EngineerUser,
    unit_repo: Annotated[UnitRepository, Depends(get_unit_repository)],
    workflow_repo: Annotated[WorkflowRepository, Depends(get_workflow_repository)],
) -> GenerateQuestionsResponse:
    """
    Generate questions for a unit.

    - **quantity**: Number of questions (5-50, default 20)
    - **types**: Question types (multiple_choice, true_false, short_answer)
    - **difficulty_distribution**: Distribution by difficulty (easy, medium, hard)
    - **format**: Export format (gift, xml)
    - **custom_instructions**: Additional instructions (optional)

    Requires unit to have content generated first.
    """
    unit = await unit_repo.get_with_relations(unit_id)
    if not unit:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Unit not found",
        )

    # Check if content exists
    if not unit.content:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Unit must have content generated before generating questions",
        )

    # Create workflow record
    workflow = await workflow_repo.create({
        "subject_id": unit.subject_id,
        "type": WorkflowType.QUESTION_GENERATION,
        "status": WorkflowStatus.PENDING,
        "created_by": current_user.id,
        "workflow_metadata": {
            "unit_id": unit_id,
            "config": data.model_dump(),
        },
    })

    # Dispatch Celery task
    generate_questions_task.delay(
        unit_id=unit_id,
        workflow_id=workflow.id,
        config=data.model_dump(),
    )

    return GenerateQuestionsResponse(
        workflow_id=workflow.id,
        message=f"Question generation started for unit {unit.number}",
    )


# =============================================================================
# UPDATE SINGLE QUESTION
# =============================================================================


@router.put(
    "/units/{unit_id}/questions/{question_index}",
    response_model=QuestionResponse,
    summary="Update a question",
    description="Edit a specific question in the question bank.",
)
async def update_question(
    unit_id: str,
    question_index: int,
    data: QuestionUpdate,
    _current_user: EngineerUser,
    unit_repo: Annotated[UnitRepository, Depends(get_unit_repository)],
    qb_repo: Annotated[QuestionBankRepository, Depends(get_question_bank_repository)],
) -> QuestionResponse:
    """
    Update a specific question.

    - **text**: Question text
    - **options**: Answer options (for multiple choice)
    - **correct_answer**: Correct answer index or text
    - **difficulty**: Difficulty level
    - **explanation**: Explanation (optional)
    """
    if not await unit_repo.exists(unit_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Unit not found",
        )

    qb = await qb_repo.get_by_unit(unit_id)
    if not qb:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Question bank not found",
        )

    questions = list(qb.questions)
    if question_index < 0 or question_index >= len(questions):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Question index {question_index} not found",
        )

    # Update question
    question = questions[question_index]
    update_data = data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        question[key] = value

    questions[question_index] = question

    # Save updated questions
    await qb_repo.create_or_update(unit_id, {"questions": questions})

    # Regenerate GIFT/XML files
    regenerate_gift_task.delay(unit_id)

    return QuestionResponse(
        index=question_index,
        text=question.get("text", ""),
        type=question.get("type", "multiple_choice"),
        options=question.get("options"),
        correct_answer=question.get("correct_answer", 0),
        difficulty=question.get("difficulty", "medium"),
        explanation=question.get("explanation"),
    )


# =============================================================================
# DELETE QUESTION
# =============================================================================


@router.delete(
    "/units/{unit_id}/questions/{question_index}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a question",
    description="Remove a question from the question bank.",
)
async def delete_question(
    unit_id: str,
    question_index: int,
    _current_user: EngineerUser,
    unit_repo: Annotated[UnitRepository, Depends(get_unit_repository)],
    qb_repo: Annotated[QuestionBankRepository, Depends(get_question_bank_repository)],
) -> None:
    """Delete a specific question from the question bank."""
    if not await unit_repo.exists(unit_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Unit not found",
        )

    qb = await qb_repo.get_by_unit(unit_id)
    if not qb:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Question bank not found",
        )

    questions = list(qb.questions)
    if question_index < 0 or question_index >= len(questions):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Question index {question_index} not found",
        )

    # Remove question
    questions.pop(question_index)

    # Save updated questions
    await qb_repo.create_or_update(
        unit_id, {"questions": questions, "total_questions": len(questions)}
    )

    # Regenerate GIFT/XML files
    regenerate_gift_task.delay(unit_id)


# =============================================================================
# ADD QUESTION
# =============================================================================


@router.post(
    "/units/{unit_id}/questions",
    response_model=QuestionResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Add a question",
    description="Add a new question to the question bank.",
)
async def add_question(
    unit_id: str,
    data: QuestionUpdate,
    _current_user: EngineerUser,
    unit_repo: Annotated[UnitRepository, Depends(get_unit_repository)],
    qb_repo: Annotated[QuestionBankRepository, Depends(get_question_bank_repository)],
) -> QuestionResponse:
    """Add a new question to the question bank."""
    if not await unit_repo.exists(unit_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Unit not found",
        )

    qb = await qb_repo.get_by_unit(unit_id)
    if not qb:
        # Create new question bank
        qb = await qb_repo.create_or_update(
            unit_id,
            {"questions": [], "total_questions": 0},
        )

    questions = list(qb.questions)
    new_question = data.model_dump(exclude_unset=True)
    new_question.setdefault("type", "multiple_choice")
    new_question.setdefault("difficulty", "medium")

    questions.append(new_question)
    new_index = len(questions) - 1

    await qb_repo.create_or_update(
        unit_id, {"questions": questions, "total_questions": len(questions)}
    )

    # Regenerate GIFT/XML files
    regenerate_gift_task.delay(unit_id)

    return QuestionResponse(
        index=new_index,
        text=new_question.get("text", ""),
        type=new_question.get("type", "multiple_choice"),
        options=new_question.get("options"),
        correct_answer=new_question.get("correct_answer", 0),
        difficulty=new_question.get("difficulty", "medium"),
        explanation=new_question.get("explanation"),
    )


# =============================================================================
# BULK QUESTION GENERATION FOR ALL UNITS
# =============================================================================


@router.post(
    "/generate-all/{subject_id}",
    response_model=BulkGenerateQuestionsResponse,
    status_code=status.HTTP_202_ACCEPTED,
    summary="Generate questions for all units",
    description="Start question generation workflow for all units in a subject that have content.",
)
async def generate_all_questions(
    subject_id: str,
    data: GenerateQuestionsRequest,
    current_user: EngineerUser,
    subject_repo: Annotated[SubjectRepository, Depends(get_subject_repository)],
    unit_repo: Annotated[UnitRepository, Depends(get_unit_repository)],
    workflow_repo: Annotated[WorkflowRepository, Depends(get_workflow_repository)],
) -> BulkGenerateQuestionsResponse:
    """
    Generate questions for all units in a subject.

    Only units with generated content will have questions created.
    A separate workflow is created for each unit.

    - **quantity**: Number of questions per unit (5-50, default 20)
    - **types**: Question types (multiple_choice, true_false, short_answer)
    - **difficulty_distribution**: Distribution by difficulty (easy, medium, hard)
    - **format**: Export format (gift, xml)
    - **custom_instructions**: Additional instructions (optional)
    """
    subject = await subject_repo.get_with_relations(subject_id)
    if not subject:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Subject not found",
        )

    # Get all units for the subject
    units = await unit_repo.get_by_subject(subject_id)
    if not units:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Subject has no units",
        )

    # Filter units that have content
    units_with_content = [u for u in units if u.content]
    if not units_with_content:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No units with content found. Generate content first.",
        )

    # Create workflows and dispatch tasks for each unit
    workflows_info = []
    config = data.model_dump()

    for unit in units_with_content:
        workflow = await workflow_repo.create({
            "subject_id": subject_id,
            "type": WorkflowType.QUESTION_GENERATION,
            "status": WorkflowStatus.PENDING,
            "created_by": current_user.id,
            "workflow_metadata": {
                "unit_id": unit.id,
                "config": config,
                "bulk_generation": True,
            },
        })

        # Dispatch Celery task
        generate_questions_task.delay(
            unit_id=unit.id,
            workflow_id=workflow.id,
            config=config,
        )

        workflows_info.append({
            "unit_id": unit.id,
            "unit_number": unit.number,
            "workflow_id": workflow.id,
        })

    return BulkGenerateQuestionsResponse(
        subject_id=subject_id,
        workflows=workflows_info,
        total_units=len(workflows_info),
        message=f"Question generation started for {len(workflows_info)} units",
    )