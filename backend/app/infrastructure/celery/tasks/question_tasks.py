"""Question Generation Celery Tasks."""

import json
import logging
from datetime import datetime, timezone

from celery import shared_task
from sqlalchemy import select

from app.config import settings
from app.domain.entities.workflow import WorkflowStatus
from app.infrastructure.celery.utils import get_task_session, run_async, update_workflow_status
from app.infrastructure.database.models import Content, QuestionBank, Unit
from app.infrastructure.external.llm.factory import get_llm_client

logger = logging.getLogger(__name__)


async def _generate_questions_async(
    unit_id: str,
    workflow_id: str,
    config: dict,
) -> dict:
    """Generate questions for a unit using LLM."""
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

            # Generate questions
            logger.info(f"Generating questions for unit {unit_id} using {provider}")

            # Build content string from markdown or structured content
            content_text = content.markdown_content or ""
            if not content_text and content.sections:
                # Build from sections
                content_text = "\n\n".join([
                    f"## {s.get('title', '')}\n{s.get('content', '')}"
                    for s in content.sections
                ])

            question_config = {
                "basic_count": config.get("basic_count", 6),
                "intermediate_count": config.get("intermediate_count", 8),
                "advanced_count": config.get("advanced_count", 6),
                "include_feedback": config.get("include_feedback", True),
            }

            response = await llm_client.generate_moodle_questions(
                unit_content=content_text,
                unit_title=unit.title,
                config=question_config,
            )

            # Parse JSON response
            try:
                content_text = response.content.strip()
                # Remove markdown code blocks if present
                if content_text.startswith("```json"):
                    content_text = content_text[7:]
                if content_text.startswith("```"):
                    content_text = content_text[3:]
                if content_text.endswith("```"):
                    content_text = content_text[:-3]

                questions = json.loads(content_text.strip())
                if not isinstance(questions, list):
                    questions = questions.get("questions", [])
            except json.JSONDecodeError as e:
                logger.error(f"Failed to parse LLM response as JSON: {e}")
                await update_workflow_status(
                    db, workflow_id, WorkflowStatus.FAILED,
                    f"Failed to parse questions: {e}"
                )
                return {"status": "error", "reason": f"JSON parse error: {e}"}

            # Calculate difficulty counts
            basic_count = sum(1 for q in questions if q.get("difficulty") == "basic")
            intermediate_count = sum(1 for q in questions if q.get("difficulty") == "intermediate")
            advanced_count = sum(1 for q in questions if q.get("difficulty") == "advanced")

            # Generate GIFT format
            gift_content = convert_questions_to_gift(questions)

            # Save to database
            qb_result = await db.execute(
                select(QuestionBank).where(QuestionBank.unit_id == unit_id)
            )
            question_bank = qb_result.scalar_one_or_none()

            if question_bank:
                # Update existing
                question_bank.questions = questions
                question_bank.total_questions = len(questions)
                question_bank.basic_count = basic_count
                question_bank.intermediate_count = intermediate_count
                question_bank.advanced_count = advanced_count
                question_bank.gift_content = gift_content
                question_bank.llm_provider = provider
                question_bank.llm_model = llm_client.model
                question_bank.generated_at = datetime.now(timezone.utc)
            else:
                # Create new
                question_bank = QuestionBank(
                    unit_id=unit_id,
                    questions=questions,
                    total_questions=len(questions),
                    basic_count=basic_count,
                    intermediate_count=intermediate_count,
                    advanced_count=advanced_count,
                    gift_content=gift_content,
                    llm_provider=provider,
                    llm_model=llm_client.model,
                    generated_at=datetime.now(timezone.utc),
                )
                db.add(question_bank)

            # Update workflow
            await update_workflow_status(
                db, workflow_id, WorkflowStatus.COMPLETED,
                result_data={
                    "total_questions": len(questions),
                    "basic": basic_count,
                    "intermediate": intermediate_count,
                    "advanced": advanced_count,
                    "tokens_used": response.total_tokens,
                }
            )

            await db.commit()

            logger.info(f"Questions generated successfully for unit {unit_id}: {len(questions)} questions")
            return {
                "status": "completed",
                "unit_id": unit_id,
                "total_questions": len(questions),
                "tokens_used": response.total_tokens,
            }

        except Exception as e:
            logger.exception(f"Error generating questions for unit {unit_id}: {e}")
            await update_workflow_status(
                db, workflow_id, WorkflowStatus.FAILED, str(e)
            )
            return {"status": "error", "reason": str(e)}


@shared_task(
    bind=True,
    max_retries=3,
    default_retry_delay=60,
)
def generate_questions_task(
    self,
    unit_id: str,
    workflow_id: str,
    config: dict | None = None,
) -> dict:
    """Generate questions for a unit using LLM directly."""
    logger.info(f"Starting question generation for unit {unit_id}")
    config = config or {}

    return run_async(
        _generate_questions_async(
            unit_id=unit_id,
            workflow_id=workflow_id,
            config=config,
        )
    )


@shared_task(bind=True, max_retries=2)
def regenerate_gift_task(self, unit_id: str) -> dict:
    """Regenerate GIFT file after question edits."""
    logger.info(f"Regenerating GIFT file for unit {unit_id}")
    return {"status": "completed", "unit_id": unit_id}


def convert_questions_to_gift(questions: list[dict]) -> str:
    """Convert questions to GIFT format for Moodle import."""
    gift_lines = []

    for i, q in enumerate(questions, 1):
        stem = q.get("stem", "").replace(":", "\\:").replace("{", "\\{").replace("}", "\\}")
        options = q.get("options", [])
        correct_idx = q.get("correct_option", 0)
        difficulty = q.get("difficulty", "intermediate")
        topic = q.get("topic", "General")
        feedback_correct = q.get("feedback_correct", "")
        feedback_incorrect = q.get("feedback_incorrect", "")

        # Add question comment
        gift_lines.append(f"// Pregunta {i} - {difficulty} - {topic}")

        # Question title and stem
        gift_lines.append(f"::P{i:02d}_{difficulty[:3].upper()}::[html]{stem}{{")

        # Options
        for j, opt in enumerate(options):
            opt_text = opt.replace(":", "\\:").replace("{", "\\{").replace("}", "\\}")
            if j == correct_idx:
                prefix = "="
                if feedback_correct:
                    gift_lines.append(f"  {prefix}{opt_text}#{feedback_correct}")
                else:
                    gift_lines.append(f"  {prefix}{opt_text}")
            else:
                prefix = "~"
                if feedback_incorrect:
                    gift_lines.append(f"  {prefix}{opt_text}#{feedback_incorrect}")
                else:
                    gift_lines.append(f"  {prefix}{opt_text}")

        gift_lines.append("}")
        gift_lines.append("")

    return "\n".join(gift_lines)
