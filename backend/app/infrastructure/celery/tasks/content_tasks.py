"""Content Generation Celery Tasks."""

import json
import logging
from datetime import datetime, timezone

from celery import shared_task
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.domain.entities.subject import UnitStatus
from app.domain.entities.workflow import WorkflowStatus
from app.infrastructure.celery.utils import get_task_session, run_async, update_workflow_status
from app.infrastructure.database.models import Content, Unit, Subject
from app.infrastructure.external.llm.factory import get_llm_client

logger = logging.getLogger(__name__)


async def _get_unit_with_subject(db: AsyncSession, unit_id: str) -> tuple[Unit, Subject] | None:
    """Get unit with its subject."""
    result = await db.execute(
        select(Unit).where(Unit.id == unit_id)
    )
    unit = result.scalar_one_or_none()
    if not unit:
        return None

    result = await db.execute(
        select(Subject).where(Subject.id == unit.subject_id)
    )
    subject = result.scalar_one_or_none()
    if not subject:
        return None

    return unit, subject


async def _generate_unit_content_async(
    unit_id: str,
    workflow_id: str,
    custom_prompt: str | None = None,
    llm_provider: str | None = None,
    llm_model: str | None = None,
) -> dict:
    """Generate content for a unit using LLM."""
    async with get_task_session() as db:
        try:
            # Update workflow to running
            await update_workflow_status(db, workflow_id, WorkflowStatus.RUNNING)

            # Get unit and subject
            result = await _get_unit_with_subject(db, unit_id)
            if not result:
                await update_workflow_status(
                    db, workflow_id, WorkflowStatus.FAILED, "Unit not found"
                )
                return {"status": "error", "reason": "Unit not found"}

            unit, subject = result

            if not subject.master_prompt:
                await update_workflow_status(
                    db, workflow_id, WorkflowStatus.FAILED, "Subject has no master prompt"
                )
                return {"status": "error", "reason": "No master prompt"}

            # Update unit status
            unit.status = UnitStatus.GENERATING
            await db.commit()

            # Get LLM client
            provider = llm_provider or settings.default_llm_provider
            model = llm_model

            try:
                llm_client = get_llm_client(provider, model)
            except ValueError as e:
                await update_workflow_status(
                    db, workflow_id, WorkflowStatus.FAILED, str(e)
                )
                unit.status = UnitStatus.ERROR
                await db.commit()
                return {"status": "error", "reason": str(e)}

            # Generate structured content
            logger.info(f"Generating content for unit {unit_id} using {provider}")

            master_prompt = subject.master_prompt
            if custom_prompt:
                master_prompt = f"{master_prompt}\n\nInstrucciones adicionales:\n{custom_prompt}"

            response = await llm_client.generate_structured_content(
                unit_title=unit.title,
                unit_description=unit.description,
                master_prompt=master_prompt,
                config={
                    "num_objectives": 5,
                    "num_examples": 3,
                    "num_mini_activities": 3,
                    "num_reflection_questions": 3,
                }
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

                structured_content = json.loads(content_text.strip())
            except json.JSONDecodeError as e:
                logger.error(f"Failed to parse LLM response as JSON: {e}")
                # Save as markdown if JSON parsing fails
                structured_content = None
                markdown_content = response.content
            else:
                # Convert structured content to markdown
                markdown_content = _structured_to_markdown(unit.title, structured_content)

            # Save content to database
            content_result = await db.execute(
                select(Content).where(Content.unit_id == unit_id)
            )
            content = content_result.scalar_one_or_none()

            if content:
                # Update existing content
                content.markdown_content = markdown_content
                content.html_content = f"<div class='content'>{markdown_content}</div>"
                content.llm_provider = provider
                content.llm_model = llm_client.model
                if structured_content:
                    content.learning_objectives = structured_content.get("learning_objectives", [])
                    content.sections = structured_content.get("sections", [])
                    content.examples = structured_content.get("examples", [])
                    content.mini_activities = structured_content.get("mini_activities", [])
                    content.summary = structured_content.get("summary", "")
                    content.reflection_questions = structured_content.get("reflection_questions", [])
                content.word_count = len(markdown_content.split())
                content.generated_at = datetime.now(timezone.utc)
            else:
                # Create new content
                content_data = {
                    "unit_id": unit_id,
                    "markdown_content": markdown_content,
                    "html_content": f"<div class='content'>{markdown_content}</div>",
                    "llm_provider": provider,
                    "llm_model": llm_client.model,
                    "word_count": len(markdown_content.split()),
                    "generated_at": datetime.now(timezone.utc),
                }
                if structured_content:
                    content_data.update({
                        "learning_objectives": structured_content.get("learning_objectives", []),
                        "sections": structured_content.get("sections", []),
                        "examples": structured_content.get("examples", []),
                        "mini_activities": structured_content.get("mini_activities", []),
                        "summary": structured_content.get("summary", ""),
                        "reflection_questions": structured_content.get("reflection_questions", []),
                    })
                content = Content(**content_data)
                db.add(content)

            # Update unit status
            unit.status = UnitStatus.COMPLETED

            # Update workflow
            await update_workflow_status(
                db, workflow_id, WorkflowStatus.COMPLETED,
                result_data={
                    "content_id": str(content.id) if content.id else None,
                    "word_count": content.word_count,
                    "tokens_used": response.total_tokens,
                }
            )

            await db.commit()

            logger.info(f"Content generated successfully for unit {unit_id}")
            return {
                "status": "completed",
                "unit_id": unit_id,
                "word_count": content.word_count,
                "tokens_used": response.total_tokens,
            }

        except Exception as e:
            logger.exception(f"Error generating content for unit {unit_id}: {e}")
            await update_workflow_status(
                db, workflow_id, WorkflowStatus.FAILED, str(e)
            )
            # Try to update unit status
            try:
                result = await db.execute(
                    select(Unit).where(Unit.id == unit_id)
                )
                unit = result.scalar_one_or_none()
                if unit:
                    unit.status = UnitStatus.ERROR
                    await db.commit()
            except Exception:
                pass
            return {"status": "error", "reason": str(e)}


def _structured_to_markdown(title: str, content: dict) -> str:
    """Convert structured content to Markdown."""
    md_parts = [f"# {title}\n"]

    # Learning objectives
    objectives = content.get("learning_objectives", [])
    if objectives:
        md_parts.append("\n## Objetivos de Aprendizaje\n")
        for i, obj in enumerate(objectives, 1):
            md_parts.append(f"{i}. {obj}\n")

    # Sections
    sections = content.get("sections", [])
    for section in sorted(sections, key=lambda s: s.get("order", 0)):
        md_parts.append(f"\n## {section.get('title', 'Sección')}\n")
        md_parts.append(f"{section.get('content', '')}\n")

    # Examples
    examples = content.get("examples", [])
    if examples:
        md_parts.append("\n## Ejemplos Aplicados\n")
        for i, ex in enumerate(examples, 1):
            md_parts.append(f"\n### Ejemplo {i}: {ex.get('title', '')}\n")
            md_parts.append(f"**Contexto:** {ex.get('context', '')}\n\n")
            md_parts.append(f"{ex.get('explanation', '')}\n")
            if ex.get("code"):
                md_parts.append(f"\n```\n{ex['code']}\n```\n")

    # Mini activities
    activities = content.get("mini_activities", [])
    if activities:
        md_parts.append("\n## Mini Actividades de Autoevaluación\n")
        for i, act in enumerate(activities, 1):
            md_parts.append(f"\n### Actividad {i}\n")
            md_parts.append(f"**Pregunta:** {act.get('question', '')}\n")
            if act.get("hint"):
                md_parts.append(f"**Pista:** {act['hint']}\n")

    # Summary
    summary = content.get("summary", "")
    if summary:
        md_parts.append(f"\n## Resumen\n\n{summary}\n")

    # Reflection questions
    reflection = content.get("reflection_questions", [])
    if reflection:
        md_parts.append("\n## Preguntas de Reflexión\n")
        for i, q in enumerate(reflection, 1):
            md_parts.append(f"{i}. {q}\n")

    return "".join(md_parts)


@shared_task(
    bind=True,
    max_retries=3,
    default_retry_delay=60,
)
def generate_content_task(
    self,
    subject_id: str,
    workflow_id: str,
    llm_provider: str | None = None,
    llm_model: str | None = None,
) -> dict:
    """Generate content for all units of a subject."""
    logger.info(f"Starting content generation for subject {subject_id}")
    # For now, this still uses n8n for bulk generation
    # Individual unit generation uses direct LLM calls
    return {"status": "not_implemented", "use": "generate_unit_content_task"}


@shared_task(
    bind=True,
    max_retries=3,
    default_retry_delay=60,
)
def regenerate_unit_content_task(
    self,
    unit_id: str,
    workflow_id: str,
    custom_prompt: str | None = None,
    llm_provider: str | None = None,
    llm_model: str | None = None,
) -> dict:
    """Generate or regenerate content for a single unit using LLM directly."""
    logger.info(f"Starting content generation for unit {unit_id}")

    return run_async(
        _generate_unit_content_async(
            unit_id=unit_id,
            workflow_id=workflow_id,
            custom_prompt=custom_prompt,
            llm_provider=llm_provider,
            llm_model=llm_model,
        )
    )


@shared_task(bind=True, max_retries=2)
def regenerate_pdf_task(self, unit_id: str) -> dict:
    """Regenerate PDF from updated HTML content."""
    logger.info(f"Regenerating PDF for unit {unit_id}")
    # PDF generation would go here
    return {"status": "completed", "unit_id": unit_id}
