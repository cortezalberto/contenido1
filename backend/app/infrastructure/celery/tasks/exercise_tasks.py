"""Exercise Generation Celery Tasks."""

import json
import logging
from datetime import datetime, timezone

from celery import shared_task
from sqlalchemy import select

from app.config import settings
from app.domain.entities.workflow import WorkflowStatus
from app.infrastructure.celery.utils import get_task_session, run_async, update_workflow_status
from app.infrastructure.database.models import Content, ExerciseBank, Unit
from app.infrastructure.external.llm.factory import get_llm_client

logger = logging.getLogger(__name__)


async def _generate_exercises_async(
    unit_id: str,
    workflow_id: str,
    config: dict,
) -> dict:
    """Generate programming exercises for a unit using LLM."""
    async with get_task_session() as db:
        try:
            # Update workflow to running
            await update_workflow_status(db, workflow_id, WorkflowStatus.RUNNING)

            # Get unit
            result = await db.execute(
                select(Unit).where(Unit.id == unit_id)
            )
            unit = result.scalar_one_or_none()
            if not unit:
                await update_workflow_status(
                    db, workflow_id, WorkflowStatus.FAILED, "Unit not found"
                )
                return {"status": "error", "reason": "Unit not found"}

            # Get content for the unit
            content_result = await db.execute(
                select(Content).where(Content.unit_id == unit_id)
            )
            content = content_result.scalar_one_or_none()
            if not content:
                await update_workflow_status(
                    db, workflow_id, WorkflowStatus.FAILED, "Content not generated yet"
                )
                return {"status": "error", "reason": "Content not generated yet"}

            # Get LLM client
            provider = config.get("llm_provider") or settings.default_llm_provider
            model = config.get("llm_model")

            try:
                llm_client = get_llm_client(provider, model)
            except ValueError as e:
                await update_workflow_status(
                    db, workflow_id, WorkflowStatus.FAILED, str(e)
                )
                return {"status": "error", "reason": str(e)}

            # Generate exercises
            logger.info(f"Generating exercises for unit {unit_id} using {provider}")

            # Build content string from markdown or structured content
            content_text = content.markdown_content or ""
            if not content_text and content.sections:
                content_text = "\n\n".join([
                    f"## {s.get('title', '')}\n{s.get('content', '')}"
                    for s in content.sections
                ])

            exercise_config = {
                "programming_language": config.get("programming_language", "python"),
                "basic_count": config.get("basic_count", 4),
                "intermediate_count": config.get("intermediate_count", 4),
                "advanced_count": config.get("advanced_count", 2),
                "include_hints": config.get("include_hints", True),
                "include_solutions": config.get("include_solutions", True),
            }

            response = await llm_client.generate_programming_exercises(
                unit_content=content_text,
                unit_title=unit.title,
                config=exercise_config,
            )

            # Parse JSON response
            try:
                response_text = response.content.strip()
                # Remove markdown code blocks if present
                if response_text.startswith("```json"):
                    response_text = response_text[7:]
                if response_text.startswith("```"):
                    response_text = response_text[3:]
                if response_text.endswith("```"):
                    response_text = response_text[:-3]

                exercises = json.loads(response_text.strip())
                if not isinstance(exercises, list):
                    exercises = exercises.get("exercises", [])
            except json.JSONDecodeError as e:
                logger.error(f"Failed to parse LLM response as JSON: {e}")
                await update_workflow_status(
                    db, workflow_id, WorkflowStatus.FAILED,
                    f"Failed to parse exercises: {e}"
                )
                return {"status": "error", "reason": f"JSON parse error: {e}"}

            # Calculate level counts
            basic_count = sum(1 for e in exercises if e.get("level") == "basic")
            intermediate_count = sum(1 for e in exercises if e.get("level") == "intermediate")
            advanced_count = sum(1 for e in exercises if e.get("level") == "advanced")

            # Save to database
            eb_result = await db.execute(
                select(ExerciseBank).where(ExerciseBank.unit_id == unit_id)
            )
            exercise_bank = eb_result.scalar_one_or_none()

            if exercise_bank:
                # Update existing
                exercise_bank.exercises = exercises
                exercise_bank.programming_language = exercise_config["programming_language"]
                exercise_bank.total_exercises = len(exercises)
                exercise_bank.basic_count = basic_count
                exercise_bank.intermediate_count = intermediate_count
                exercise_bank.advanced_count = advanced_count
                exercise_bank.llm_provider = provider
                exercise_bank.llm_model = llm_client.model
                exercise_bank.generated_at = datetime.now(timezone.utc)
            else:
                # Create new
                exercise_bank = ExerciseBank(
                    unit_id=unit_id,
                    exercises=exercises,
                    programming_language=exercise_config["programming_language"],
                    total_exercises=len(exercises),
                    basic_count=basic_count,
                    intermediate_count=intermediate_count,
                    advanced_count=advanced_count,
                    llm_provider=provider,
                    llm_model=llm_client.model,
                    generated_at=datetime.now(timezone.utc),
                )
                db.add(exercise_bank)

            # Update workflow
            await update_workflow_status(
                db, workflow_id, WorkflowStatus.COMPLETED,
                result_data={
                    "total_exercises": len(exercises),
                    "language": exercise_config["programming_language"],
                    "basic": basic_count,
                    "intermediate": intermediate_count,
                    "advanced": advanced_count,
                    "tokens_used": response.total_tokens,
                }
            )

            await db.commit()

            logger.info(f"Exercises generated successfully for unit {unit_id}: {len(exercises)} exercises")
            return {
                "status": "completed",
                "unit_id": unit_id,
                "total_exercises": len(exercises),
                "language": exercise_config["programming_language"],
                "tokens_used": response.total_tokens,
            }

        except Exception as e:
            logger.exception(f"Error generating exercises for unit {unit_id}: {e}")
            await update_workflow_status(
                db, workflow_id, WorkflowStatus.FAILED, str(e)
            )
            return {"status": "error", "reason": str(e)}


@shared_task(
    bind=True,
    max_retries=3,
    default_retry_delay=60,
)
def generate_exercises_task(
    self,
    unit_id: str,
    workflow_id: str,
    config: dict | None = None,
) -> dict:
    """Generate programming exercises for a unit using LLM directly."""
    logger.info(f"Starting exercise generation for unit {unit_id}")
    config = config or {}

    return run_async(
        _generate_exercises_async(
            unit_id=unit_id,
            workflow_id=workflow_id,
            config=config,
        )
    )
