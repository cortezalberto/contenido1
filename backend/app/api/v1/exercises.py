"""Exercise Generation Endpoints."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status

from app.api.deps import (
    EngineerUser,
    get_unit_repository,
    get_exercise_bank_repository,
    get_workflow_repository,
    get_subject_repository,
)
from app.domain.entities.workflow import WorkflowStatus, WorkflowType
from app.infrastructure.celery.tasks.exercise_tasks import generate_exercises_task
from app.infrastructure.repositories.subject_repository import (
    ExerciseBankRepository,
    SubjectRepository,
    UnitRepository,
)
from app.infrastructure.repositories.workflow_repository import WorkflowRepository
from app.schemas.subject import ExerciseBankResponse, ExerciseSchema, ExerciseUpdate
from app.schemas.workflow import (
    BulkGenerateExercisesResponse,
    GenerateExercisesRequest,
    GenerateExercisesResponse,
)

router = APIRouter()


# =============================================================================
# GENERATE EXERCISES FOR UNIT
# =============================================================================


@router.post(
    "/units/{unit_id}/generate",
    response_model=GenerateExercisesResponse,
    status_code=status.HTTP_202_ACCEPTED,
    summary="Generate exercises for unit",
    description="Start exercise generation workflow for a unit.",
)
async def generate_unit_exercises(
    unit_id: str,
    data: GenerateExercisesRequest,
    current_user: EngineerUser,
    unit_repo: Annotated[UnitRepository, Depends(get_unit_repository)],
    workflow_repo: Annotated[WorkflowRepository, Depends(get_workflow_repository)],
) -> GenerateExercisesResponse:
    """
    Generate programming exercises for a unit.

    - **programming_language**: Target language (python, java, c, etc.)
    - **total_exercises**: Total number of exercises (3-30, default 10)
    - **basic_count**: Number of basic exercises
    - **intermediate_count**: Number of intermediate exercises
    - **advanced_count**: Number of advanced exercises
    - **include_hints**: Include hints for each exercise
    - **include_solutions**: Include solution code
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
            detail="Unit must have content generated before generating exercises",
        )

    # Create workflow record
    workflow = await workflow_repo.create({
        "subject_id": unit.subject_id,
        "type": WorkflowType.EXERCISE_GENERATION,
        "status": WorkflowStatus.PENDING,
        "created_by": current_user.id,
        "workflow_metadata": {
            "unit_id": unit_id,
            "config": data.model_dump(),
        },
    })

    # Dispatch Celery task
    generate_exercises_task.delay(
        unit_id=unit_id,
        workflow_id=workflow.id,
        config=data.model_dump(),
    )

    return GenerateExercisesResponse(
        workflow_id=workflow.id,
        message=f"Exercise generation started for unit {unit.number}",
    )


# =============================================================================
# GET EXERCISE BANK
# =============================================================================


@router.get(
    "/units/{unit_id}",
    response_model=ExerciseBankResponse,
    summary="Get exercise bank",
    description="Get all exercises for a unit.",
)
async def get_exercise_bank(
    unit_id: str,
    _current_user: EngineerUser,
    unit_repo: Annotated[UnitRepository, Depends(get_unit_repository)],
    eb_repo: Annotated[ExerciseBankRepository, Depends(get_exercise_bank_repository)],
) -> ExerciseBankResponse:
    """Get the exercise bank for a unit."""
    if not await unit_repo.exists(unit_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Unit not found",
        )

    eb = await eb_repo.get_by_unit(unit_id)
    if not eb:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Exercise bank not found",
        )

    return ExerciseBankResponse.model_validate(eb)


# =============================================================================
# UPDATE SINGLE EXERCISE
# =============================================================================


@router.put(
    "/units/{unit_id}/exercises/{exercise_index}",
    response_model=ExerciseSchema,
    summary="Update an exercise",
    description="Edit a specific exercise in the exercise bank.",
)
async def update_exercise(
    unit_id: str,
    exercise_index: int,
    data: ExerciseUpdate,
    _current_user: EngineerUser,
    unit_repo: Annotated[UnitRepository, Depends(get_unit_repository)],
    eb_repo: Annotated[ExerciseBankRepository, Depends(get_exercise_bank_repository)],
) -> ExerciseSchema:
    """
    Update a specific exercise.

    - **title**: Exercise title
    - **statement**: Problem statement
    - **language**: Programming language
    - **level**: Difficulty level (basic, intermediate, advanced)
    - **input_example**: Example input
    - **output_example**: Expected output
    - **hints**: List of hints
    - **solution**: Solution code
    - **topics**: List of topics covered
    """
    if not await unit_repo.exists(unit_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Unit not found",
        )

    eb = await eb_repo.get_by_unit(unit_id)
    if not eb:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Exercise bank not found",
        )

    exercises = list(eb.exercises)
    if exercise_index < 0 or exercise_index >= len(exercises):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Exercise index {exercise_index} not found",
        )

    # Update exercise
    exercise = exercises[exercise_index]
    update_data = data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        exercise[key] = value

    exercises[exercise_index] = exercise

    # Save updated exercises and recalculate stats
    await eb_repo.create_or_update(unit_id, {"exercises": exercises})
    eb = await eb_repo.get_by_unit(unit_id)
    if eb:
        await eb_repo.update_stats(eb)

    return ExerciseSchema(**exercise)


# =============================================================================
# DELETE EXERCISE
# =============================================================================


@router.delete(
    "/units/{unit_id}/exercises/{exercise_index}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete an exercise",
    description="Remove an exercise from the exercise bank.",
)
async def delete_exercise(
    unit_id: str,
    exercise_index: int,
    _current_user: EngineerUser,
    unit_repo: Annotated[UnitRepository, Depends(get_unit_repository)],
    eb_repo: Annotated[ExerciseBankRepository, Depends(get_exercise_bank_repository)],
) -> None:
    """Delete a specific exercise from the exercise bank."""
    if not await unit_repo.exists(unit_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Unit not found",
        )

    eb = await eb_repo.get_by_unit(unit_id)
    if not eb:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Exercise bank not found",
        )

    exercises = list(eb.exercises)
    if exercise_index < 0 or exercise_index >= len(exercises):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Exercise index {exercise_index} not found",
        )

    # Remove exercise
    exercises.pop(exercise_index)

    # Save updated exercises
    await eb_repo.create_or_update(
        unit_id, {"exercises": exercises, "total_exercises": len(exercises)}
    )
    eb = await eb_repo.get_by_unit(unit_id)
    if eb:
        await eb_repo.update_stats(eb)


# =============================================================================
# ADD EXERCISE
# =============================================================================


@router.post(
    "/units/{unit_id}/exercises",
    response_model=ExerciseSchema,
    status_code=status.HTTP_201_CREATED,
    summary="Add an exercise",
    description="Add a new exercise to the exercise bank.",
)
async def add_exercise(
    unit_id: str,
    data: ExerciseUpdate,
    _current_user: EngineerUser,
    unit_repo: Annotated[UnitRepository, Depends(get_unit_repository)],
    eb_repo: Annotated[ExerciseBankRepository, Depends(get_exercise_bank_repository)],
) -> ExerciseSchema:
    """Add a new exercise to the exercise bank."""
    if not await unit_repo.exists(unit_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Unit not found",
        )

    eb = await eb_repo.get_by_unit(unit_id)
    if not eb:
        # Create new exercise bank
        eb = await eb_repo.create_or_update(
            unit_id,
            {"exercises": [], "total_exercises": 0, "programming_language": "python"},
        )

    exercises = list(eb.exercises)
    new_exercise = data.model_dump(exclude_unset=True)
    new_exercise.setdefault("language", eb.programming_language)
    new_exercise.setdefault("level", "basic")
    new_exercise.setdefault("hints", [])
    new_exercise.setdefault("topics", [])

    exercises.append(new_exercise)

    await eb_repo.create_or_update(
        unit_id, {"exercises": exercises, "total_exercises": len(exercises)}
    )
    eb = await eb_repo.get_by_unit(unit_id)
    if eb:
        await eb_repo.update_stats(eb)

    return ExerciseSchema(**new_exercise)


# =============================================================================
# BULK EXERCISE GENERATION FOR ALL UNITS
# =============================================================================


@router.post(
    "/generate-all/{subject_id}",
    response_model=BulkGenerateExercisesResponse,
    status_code=status.HTTP_202_ACCEPTED,
    summary="Generate exercises for all units",
    description="Start exercise generation workflow for all units in a subject that have content.",
)
async def generate_all_exercises(
    subject_id: str,
    data: GenerateExercisesRequest,
    current_user: EngineerUser,
    subject_repo: Annotated[SubjectRepository, Depends(get_subject_repository)],
    unit_repo: Annotated[UnitRepository, Depends(get_unit_repository)],
    workflow_repo: Annotated[WorkflowRepository, Depends(get_workflow_repository)],
) -> BulkGenerateExercisesResponse:
    """
    Generate exercises for all units in a subject.

    Only units with generated content will have exercises created.
    A separate workflow is created for each unit.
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
            "type": WorkflowType.EXERCISE_GENERATION,
            "status": WorkflowStatus.PENDING,
            "created_by": current_user.id,
            "workflow_metadata": {
                "unit_id": unit.id,
                "config": config,
                "bulk_generation": True,
            },
        })

        # Dispatch Celery task
        generate_exercises_task.delay(
            unit_id=unit.id,
            workflow_id=workflow.id,
            config=config,
        )

        workflows_info.append({
            "unit_id": unit.id,
            "unit_number": unit.number,
            "workflow_id": workflow.id,
        })

    return BulkGenerateExercisesResponse(
        subject_id=subject_id,
        workflows=workflows_info,
        total_units=len(workflows_info),
        message=f"Exercise generation started for {len(workflows_info)} units",
    )
