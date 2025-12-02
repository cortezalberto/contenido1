"""Content Generation Endpoints - criterios2 implementation.

Endpoints for generating educational content using LLM providers:
- POST /units/{unit_id}/generate/theory - Generate theory/textbook content
- POST /units/{unit_id}/generate/exercises - Generate programming exercises
- POST /units/{unit_id}/generate/mcq - Generate multiple choice questions
- POST /units/{unit_id}/generate/video-script - Generate video script
"""

import json
import logging
from datetime import datetime, timezone
from typing import Annotated, Any, Literal

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field

from app.api.deps import (
    CurrentUser,
    EngineerUser,
    get_generation_history_repository,
    get_subject_repository,
    get_unit_profile_repository,
    get_unit_repository,
    get_video_script_repository,
)
from app.config import settings
from app.infrastructure.external.llm.factory import get_llm_client
from app.infrastructure.external.file_storage import FileStorageService
from app.infrastructure.repositories.subject_repository import (
    GenerationHistoryRepository,
    SubjectRepository,
    UnitProfileRepository,
    UnitRepository,
    VideoScriptRepository,
)

logger = logging.getLogger(__name__)
router = APIRouter()


# =============================================================================
# REQUEST SCHEMAS
# =============================================================================


class TheoryGenerationRequest(BaseModel):
    """Request for generating theory content."""

    depth: Literal["basic", "intermediate", "advanced"] = "intermediate"
    extension_pages: int = Field(default=10, ge=5, le=30)
    style: Literal["formal", "didactic", "examples_focused"] = "didactic"
    subtopics: list[str] | None = None
    bibliography: list[str] | None = None
    provider: str | None = None  # LLM provider override
    api_key: str | None = None  # User-provided API key (overrides server config)


class ExercisesGenerationRequest(BaseModel):
    """Request for generating exercises."""

    count: int = Field(default=20, ge=5, le=50)
    types: Literal["conceptual", "coding", "mixed"] = "mixed"
    difficulty: int = Field(default=2, ge=1, le=3)
    include_solutions: Literal["yes", "no", "hints"] = "hints"
    programming_language: str | None = "python"
    provider: str | None = None
    api_key: str | None = None  # User-provided API key (overrides server config)


class MCQGenerationRequest(BaseModel):
    """Request for generating multiple choice questions."""

    count: int = Field(default=15, ge=5, le=30)
    destination: Literal["google_forms", "moodle", "paper"] = "moodle"
    include_justification: bool = True
    difficulty_distribution: dict[str, int] | None = None  # e.g. {"basic": 5, "intermediate": 7, "advanced": 3}
    provider: str | None = None
    api_key: str | None = None  # User-provided API key (overrides server config)


class VideoScriptGenerationRequest(BaseModel):
    """Request for generating video script."""

    duration_minutes: int = Field(default=5, ge=3, le=15)
    tone: Literal["formal", "approachable", "motivational"] = "approachable"
    focus: Literal["conceptual", "practical", "review"] = "conceptual"
    provider: str | None = None
    api_key: str | None = None  # User-provided API key (overrides server config)


# =============================================================================
# RESPONSE SCHEMAS
# =============================================================================


class GenerationResponse(BaseModel):
    """Response from content generation."""

    status: str
    artifact_type: str
    content: dict[str, Any] | str | None = None
    file_path: str | None = None
    provider: str
    model: str
    tokens_used: int
    generated_at: datetime
    version: int


class GenerationJobResponse(BaseModel):
    """Response for async generation job."""

    job_id: str
    status: str
    message: str


# =============================================================================
# HELPER FUNCTIONS
# =============================================================================


def sanitize_path_component(value: str) -> str:
    """Sanitize a string for use in file paths to prevent path traversal."""
    if not value:
        return "unknown"
    # Remove path traversal attempts and invalid characters
    sanitized = value.replace("..", "").replace("/", "_").replace("\\", "_")
    # Remove other potentially problematic characters
    sanitized = "".join(c for c in sanitized if c.isalnum() or c in " _-")
    return sanitized.strip() or "unknown"


async def get_unit_context(
    unit_id: str,
    unit_repo: UnitRepository,
    subject_repo: SubjectRepository,
) -> dict[str, Any]:
    """Get full context for a unit including subject, career, faculty, university."""
    unit = await unit_repo.get_by_id(unit_id)
    if not unit:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Unit not found")

    # Load subject with full academic hierarchy
    subject = await subject_repo.get_with_hierarchy(str(unit.subject_id))
    if not subject:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Subject not found")

    # Extract hierarchy names with sanitization for file paths
    career = subject.career
    faculty = career.faculty if career else None
    university = faculty.university if faculty else None

    return {
        "unit": unit,
        "subject": subject,
        "unit_title": unit.title,
        "unit_description": unit.description,
        "subject_name": subject.name,
        "subject_description": subject.description,
        "master_prompt": subject.master_prompt or "",
        "career_id": str(subject.career_id) if subject.career_id else None,
        # Hierarchy info for file storage (sanitized)
        "university_name": sanitize_path_component(university.name) if university else "default",
        "faculty_name": sanitize_path_component(faculty.name) if faculty else "default",
        "career_name": sanitize_path_component(career.name) if career else "default",
    }


def build_theory_prompt(
    context: dict[str, Any],
    request: TheoryGenerationRequest,
) -> str:
    """Build the prompt for theory generation."""
    depth_descriptions = {
        "basic": "nivel básico, explicaciones simples y directas, ideal para ingresantes",
        "intermediate": "nivel intermedio, balance entre teoría y práctica",
        "advanced": "nivel avanzado, profundidad técnica y conceptual",
    }

    style_descriptions = {
        "formal": "estilo formal y académico",
        "didactic": "estilo didáctico con explicaciones paso a paso",
        "examples_focused": "enfocado en ejemplos prácticos y casos de uso",
    }

    prompt = f"""# Contexto de la Materia
{context['master_prompt']}

Materia: {context['subject_name']}
{f"Descripción: {context['subject_description']}" if context['subject_description'] else ""}

# Unidad a Desarrollar
Título: {context['unit_title']}
{f"Descripción: {context['unit_description']}" if context['unit_description'] else ""}

# Parámetros de Generación
- Profundidad: {depth_descriptions[request.depth]}
- Extensión objetivo: aproximadamente {request.extension_pages} páginas
- Estilo: {style_descriptions[request.style]}
"""

    if request.subtopics:
        prompt += f"\n# Subtemas a cubrir:\n" + "\n".join(f"- {st}" for st in request.subtopics)

    if request.bibliography:
        prompt += f"\n\n# Bibliografía de referencia:\n" + "\n".join(f"- {b}" for b in request.bibliography)

    return prompt


def build_exercises_prompt(
    context: dict[str, Any],
    request: ExercisesGenerationRequest,
) -> str:
    """Build the prompt for exercises generation."""
    type_descriptions = {
        "conceptual": "ejercicios conceptuales y teóricos",
        "coding": "ejercicios de programación/codificación",
        "mixed": "mezcla de ejercicios conceptuales y de programación",
    }

    solution_descriptions = {
        "yes": "incluir soluciones completas",
        "no": "no incluir soluciones",
        "hints": "incluir pistas progresivas sin solución completa",
    }

    return f"""# Contexto de la Materia
{context['master_prompt']}

Materia: {context['subject_name']}
Unidad: {context['unit_title']}
{f"Descripción: {context['unit_description']}" if context['unit_description'] else ""}

# Parámetros de Generación
- Cantidad de ejercicios: {request.count}
- Tipo: {type_descriptions[request.types]}
- Dificultad: nivel {request.difficulty} de 3
- Soluciones: {solution_descriptions[request.include_solutions]}
{f"- Lenguaje de programación: {request.programming_language}" if request.programming_language else ""}
"""


def build_mcq_prompt(
    context: dict[str, Any],
    request: MCQGenerationRequest,
) -> str:
    """Build the prompt for MCQ generation."""
    dest_descriptions = {
        "google_forms": "formato para importar en Google Forms",
        "moodle": "formato GIFT para importar en Moodle",
        "paper": "formato para impresión en papel",
    }

    dist = request.difficulty_distribution or {"basic": 5, "intermediate": 7, "advanced": 3}

    return f"""# Contexto de la Materia
{context['master_prompt']}

Materia: {context['subject_name']}
Unidad: {context['unit_title']}
{f"Descripción: {context['unit_description']}" if context['unit_description'] else ""}

# Parámetros de Generación
- Cantidad total de preguntas: {request.count}
- Distribución por dificultad: básicas={dist.get('basic', 5)}, intermedias={dist.get('intermediate', 7)}, avanzadas={dist.get('advanced', 3)}
- Destino: {dest_descriptions[request.destination]}
- Incluir justificación de respuesta correcta: {"Sí" if request.include_justification else "No"}
"""


def build_video_script_prompt(
    context: dict[str, Any],
    request: VideoScriptGenerationRequest,
) -> str:
    """Build the prompt for video script generation."""
    tone_descriptions = {
        "formal": "tono formal y académico",
        "approachable": "tono cercano y accesible",
        "motivational": "tono motivacional y entusiasta",
    }

    focus_descriptions = {
        "conceptual": "enfocado en explicación de conceptos",
        "practical": "enfocado en ejemplos prácticos y demostración",
        "review": "enfocado en repaso y resumen de puntos clave",
    }

    return f"""# Contexto de la Materia
{context['master_prompt']}

Materia: {context['subject_name']}
Unidad: {context['unit_title']}
{f"Descripción: {context['unit_description']}" if context['unit_description'] else ""}

# Parámetros del Guion de Video
- Duración objetivo: {request.duration_minutes} minutos
- Tono: {tone_descriptions[request.tone]}
- Enfoque: {focus_descriptions[request.focus]}

# Instrucciones
Genera un guion de video educativo que:
1. Tenga una introducción atractiva (10-15 segundos)
2. Presente los conceptos clave de forma clara
3. Incluya transiciones entre secciones
4. Tenga ejemplos o demostraciones visuales sugeridas
5. Incluya un cierre con resumen y llamada a la acción

Formato del guion:
- Usa [VISUAL: descripción] para indicar lo que debe verse en pantalla
- Usa [TRANSICIÓN] para cambios de escena
- Escribe el texto que debe narrar el presentador
"""


# =============================================================================
# GENERATION ENDPOINTS
# =============================================================================


@router.post(
    "/units/{unit_id}/generate/theory",
    response_model=GenerationResponse,
    summary="Generate theory content",
    description="Generate educational theory/textbook content for a unit using LLM.",
)
async def generate_theory(
    unit_id: str,
    request: TheoryGenerationRequest,
    current_user: EngineerUser,
    unit_repo: Annotated[UnitRepository, Depends(get_unit_repository)],
    subject_repo: Annotated[SubjectRepository, Depends(get_subject_repository)],
    history_repo: Annotated[GenerationHistoryRepository, Depends(get_generation_history_repository)],
) -> GenerationResponse:
    """Generate theory content for a unit."""
    # Get context
    context = await get_unit_context(unit_id, unit_repo, subject_repo)

    # Build prompt
    prompt = build_theory_prompt(context, request)

    # Get LLM client
    provider = request.provider or settings.default_llm_provider
    try:
        llm_client = get_llm_client(provider, api_key=request.api_key)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))

    # Generate content
    try:
        response = await llm_client.generate_structured_content(
            unit_title=context["unit_title"],
            unit_description=context["unit_description"],
            master_prompt=prompt,
            config={
                "num_objectives": 5,
                "num_examples": 3 if request.depth == "basic" else 5,
                "num_mini_activities": 3,
                "num_reflection_questions": 3,
                "tone": "didactic" if request.style == "didactic" else "academic",
            },
        )
    except Exception as e:
        logger.error(f"Theory generation failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"No se pudo generar el apunte. Error: {str(e)}",
        )

    # Parse response content
    try:
        content = json.loads(response.content)
    except json.JSONDecodeError:
        content = {"raw_content": response.content}

    # Save to file storage
    storage = FileStorageService()
    file_path = None
    try:
        unit = context["unit"]
        file_path = storage.save_json(
            university_name=context["university_name"],
            faculty_name=context["faculty_name"],
            career_name=context["career_name"],
            subject_name=sanitize_path_component(context["subject_name"]),
            unit_code=unit.number,
            unit_name=sanitize_path_component(unit.title) if unit.title else f"unit_{unit.number}",
            artifact_type="theory",
            content=content,
        )
    except Exception as e:
        logger.warning(f"Failed to save to file storage: {e}")

    # Record in history
    try:
        entry = await history_repo.create_entry(
            unit_id=unit_id,
            artifact_type="theory",
            content_snapshot=content,
            llm_provider=llm_client.provider,
            llm_model=llm_client.model,
            parameters_used={
                "depth": request.depth,
                "extension_pages": request.extension_pages,
                "style": request.style,
                "subtopics": request.subtopics,
            },
            prompt_used=prompt[:2000],  # Truncate for storage
            generated_by=current_user.id,
        )
        version = entry.version
    except Exception as e:
        logger.warning(f"Failed to record history: {e}")
        version = 1

    return GenerationResponse(
        status="success",
        artifact_type="theory",
        content=content,
        file_path=file_path,
        provider=llm_client.provider,
        model=llm_client.model,
        tokens_used=response.total_tokens,
        generated_at=datetime.now(timezone.utc),
        version=version,
    )


@router.post(
    "/units/{unit_id}/generate/exercises",
    response_model=GenerationResponse,
    summary="Generate exercises",
    description="Generate programming exercises for a unit using LLM.",
)
async def generate_exercises(
    unit_id: str,
    request: ExercisesGenerationRequest,
    current_user: EngineerUser,
    unit_repo: Annotated[UnitRepository, Depends(get_unit_repository)],
    subject_repo: Annotated[SubjectRepository, Depends(get_subject_repository)],
    history_repo: Annotated[GenerationHistoryRepository, Depends(get_generation_history_repository)],
) -> GenerationResponse:
    """Generate exercises for a unit."""
    context = await get_unit_context(unit_id, unit_repo, subject_repo)
    prompt = build_exercises_prompt(context, request)

    provider = request.provider or settings.default_llm_provider
    try:
        llm_client = get_llm_client(provider, api_key=request.api_key)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))

    # Calculate difficulty distribution
    basic = request.count // 3
    intermediate = request.count // 3
    advanced = request.count - basic - intermediate

    try:
        response = await llm_client.generate_programming_exercises(
            unit_content=prompt,
            unit_title=context["unit_title"],
            config={
                "programming_language": request.programming_language or "python",
                "basic_count": basic,
                "intermediate_count": intermediate,
                "advanced_count": advanced,
                "include_hints": request.include_solutions in ["yes", "hints"],
                "include_solutions": request.include_solutions == "yes",
            },
        )
    except Exception as e:
        logger.error(f"Exercises generation failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"No se pudieron generar los ejercicios. Error: {str(e)}",
        )

    try:
        content = json.loads(response.content)
    except json.JSONDecodeError:
        content = {"raw_content": response.content}

    # Save to file storage
    storage = FileStorageService()
    file_path = None
    try:
        unit = context["unit"]
        file_path = storage.save_json(
            university_name=context["university_name"],
            faculty_name=context["faculty_name"],
            career_name=context["career_name"],
            subject_name=sanitize_path_component(context["subject_name"]),
            unit_code=unit.number,
            unit_name=sanitize_path_component(unit.title) if unit.title else f"unit_{unit.number}",
            artifact_type="exercises",
            content=content,
        )
    except Exception as e:
        logger.warning(f"Failed to save to file storage: {e}")

    try:
        entry = await history_repo.create_entry(
            unit_id=unit_id,
            artifact_type="exercises",
            content_snapshot=content,
            llm_provider=llm_client.provider,
            llm_model=llm_client.model,
            parameters_used={
                "count": request.count,
                "types": request.types,
                "difficulty": request.difficulty,
                "include_solutions": request.include_solutions,
                "programming_language": request.programming_language,
            },
            prompt_used=prompt[:2000],
            generated_by=current_user.id,
        )
        version = entry.version
    except Exception as e:
        logger.warning(f"Failed to record history: {e}")
        version = 1

    return GenerationResponse(
        status="success",
        artifact_type="exercises",
        content=content,
        file_path=file_path,
        provider=llm_client.provider,
        model=llm_client.model,
        tokens_used=response.total_tokens,
        generated_at=datetime.now(timezone.utc),
        version=version,
    )


@router.post(
    "/units/{unit_id}/generate/mcq",
    response_model=GenerationResponse,
    summary="Generate multiple choice questions",
    description="Generate MCQ bank for a unit using LLM.",
)
async def generate_mcq(
    unit_id: str,
    request: MCQGenerationRequest,
    current_user: EngineerUser,
    unit_repo: Annotated[UnitRepository, Depends(get_unit_repository)],
    subject_repo: Annotated[SubjectRepository, Depends(get_subject_repository)],
    history_repo: Annotated[GenerationHistoryRepository, Depends(get_generation_history_repository)],
) -> GenerationResponse:
    """Generate multiple choice questions for a unit."""
    context = await get_unit_context(unit_id, unit_repo, subject_repo)
    prompt = build_mcq_prompt(context, request)

    provider = request.provider or settings.default_llm_provider
    try:
        llm_client = get_llm_client(provider, api_key=request.api_key)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))

    dist = request.difficulty_distribution or {"basic": 5, "intermediate": 7, "advanced": 3}

    try:
        response = await llm_client.generate_moodle_questions(
            unit_content=prompt,
            unit_title=context["unit_title"],
            config={
                "basic_count": dist.get("basic", 5),
                "intermediate_count": dist.get("intermediate", 7),
                "advanced_count": dist.get("advanced", 3),
                "include_feedback": request.include_justification,
            },
        )
    except Exception as e:
        logger.error(f"MCQ generation failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"No se pudieron generar las preguntas. Error: {str(e)}",
        )

    try:
        content = json.loads(response.content)
    except json.JSONDecodeError:
        content = {"raw_content": response.content}

    # Generate GIFT format for Moodle if needed
    gift_content = None
    if request.destination == "moodle" and isinstance(content, list):
        gift_lines = []
        for i, q in enumerate(content, 1):
            if isinstance(q, dict):
                stem = q.get("stem", "")
                options = q.get("options", [])
                correct = q.get("correct_option", 0)
                gift_lines.append(f"::Q{i}:: {stem} {{")
                for j, opt in enumerate(options):
                    prefix = "=" if j == correct else "~"
                    gift_lines.append(f"  {prefix} {opt}")
                gift_lines.append("}")
                gift_lines.append("")
        gift_content = "\n".join(gift_lines)

    # Save to file storage
    storage = FileStorageService()
    file_path = None
    try:
        unit = context["unit"]
        file_path = storage.save_json(
            university_name=context["university_name"],
            faculty_name=context["faculty_name"],
            career_name=context["career_name"],
            subject_name=sanitize_path_component(context["subject_name"]),
            unit_code=unit.number,
            unit_name=sanitize_path_component(unit.title) if unit.title else f"unit_{unit.number}",
            artifact_type="mcq",
            content={"questions": content, "gift_format": gift_content},
        )
    except Exception as e:
        logger.warning(f"Failed to save to file storage: {e}")

    try:
        entry = await history_repo.create_entry(
            unit_id=unit_id,
            artifact_type="mcq",
            content_snapshot={"questions": content, "gift_format": gift_content},
            llm_provider=llm_client.provider,
            llm_model=llm_client.model,
            parameters_used={
                "count": request.count,
                "destination": request.destination,
                "include_justification": request.include_justification,
                "difficulty_distribution": dist,
            },
            prompt_used=prompt[:2000],
            generated_by=current_user.id,
        )
        version = entry.version
    except Exception as e:
        logger.warning(f"Failed to record history: {e}")
        version = 1

    return GenerationResponse(
        status="success",
        artifact_type="mcq",
        content={"questions": content, "gift_format": gift_content},
        file_path=file_path,
        provider=llm_client.provider,
        model=llm_client.model,
        tokens_used=response.total_tokens,
        generated_at=datetime.now(timezone.utc),
        version=version,
    )


@router.post(
    "/units/{unit_id}/generate/video-script",
    response_model=GenerationResponse,
    summary="Generate video script",
    description="Generate video script for a unit using LLM.",
)
async def generate_video_script(
    unit_id: str,
    request: VideoScriptGenerationRequest,
    current_user: EngineerUser,
    unit_repo: Annotated[UnitRepository, Depends(get_unit_repository)],
    subject_repo: Annotated[SubjectRepository, Depends(get_subject_repository)],
    history_repo: Annotated[GenerationHistoryRepository, Depends(get_generation_history_repository)],
    video_repo: Annotated[VideoScriptRepository, Depends(get_video_script_repository)],
) -> GenerationResponse:
    """Generate video script for a unit."""
    context = await get_unit_context(unit_id, unit_repo, subject_repo)
    prompt = build_video_script_prompt(context, request)

    provider = request.provider or settings.default_llm_provider
    try:
        llm_client = get_llm_client(provider, api_key=request.api_key)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))

    system_prompt = """Eres un experto en creación de guiones para videos educativos.
Tu objetivo es crear guiones claros, atractivos y pedagógicamente efectivos.
El guion debe ser fácil de leer y seguir para el presentador."""

    try:
        response = await llm_client.generate(
            prompt=prompt,
            system_prompt=system_prompt,
            temperature=0.7,
            max_tokens=4000,
        )
    except Exception as e:
        logger.error(f"Video script generation failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"No se pudo generar el guion. Error: {str(e)}",
        )

    script_content = response.content
    word_count = len(script_content.split())
    # Estimate ~150 words per minute for narration
    estimated_duration_seconds = int((word_count / 150) * 60)

    # Save to video_scripts table
    try:
        await video_repo.create_or_update(
            unit_id=unit_id,
            data={
                "script_content": script_content,
                "duration_minutes": request.duration_minutes,
                "tone": request.tone,
                "focus": request.focus,
                "word_count": word_count,
                "estimated_duration_seconds": estimated_duration_seconds,
                "llm_provider": llm_client.provider,
                "llm_model": llm_client.model,
            },
        )
    except Exception as e:
        logger.warning(f"Failed to save video script: {e}")

    # Save to file storage
    storage = FileStorageService()
    file_path = None
    try:
        unit = context["unit"]
        file_path = storage.save_file(
            university_name=context["university_name"],
            faculty_name=context["faculty_name"],
            career_name=context["career_name"],
            subject_name=sanitize_path_component(context["subject_name"]),
            unit_code=unit.number,
            unit_name=sanitize_path_component(unit.title) if unit.title else f"unit_{unit.number}",
            artifact_type="video_script",
            content=script_content,
            extension="md",
        )
    except Exception as e:
        logger.warning(f"Failed to save to file storage: {e}")

    try:
        entry = await history_repo.create_entry(
            unit_id=unit_id,
            artifact_type="video_script",
            content_snapshot={"script": script_content, "word_count": word_count},
            llm_provider=llm_client.provider,
            llm_model=llm_client.model,
            parameters_used={
                "duration_minutes": request.duration_minutes,
                "tone": request.tone,
                "focus": request.focus,
            },
            prompt_used=prompt[:2000],
            generated_by=current_user.id,
        )
        version = entry.version
    except Exception as e:
        logger.warning(f"Failed to record history: {e}")
        version = 1

    return GenerationResponse(
        status="success",
        artifact_type="video_script",
        content={
            "script": script_content,
            "word_count": word_count,
            "estimated_duration_seconds": estimated_duration_seconds,
        },
        file_path=file_path,
        provider=llm_client.provider,
        model=llm_client.model,
        tokens_used=response.total_tokens,
        generated_at=datetime.now(timezone.utc),
        version=version,
    )


# =============================================================================
# GET ARTIFACTS ENDPOINT
# =============================================================================


@router.get(
    "/units/{unit_id}/artifacts",
    summary="Get all artifacts for a unit",
    description="Get all generated artifacts (theory, exercises, MCQ, video script) for a unit.",
)
async def get_unit_artifacts(
    unit_id: str,
    _current_user: CurrentUser,
    unit_repo: Annotated[UnitRepository, Depends(get_unit_repository)],
    history_repo: Annotated[GenerationHistoryRepository, Depends(get_generation_history_repository)],
    video_repo: Annotated[VideoScriptRepository, Depends(get_video_script_repository)],
) -> dict[str, Any]:
    """Get all artifacts for a unit."""
    if not await unit_repo.exists(unit_id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Unit not found")

    artifacts = {}

    # Get latest of each artifact type from history
    for artifact_type in ["theory", "exercises", "mcq", "video_script"]:
        entries = await history_repo.get_by_unit_and_type(unit_id, artifact_type)
        if entries:
            latest = entries[0]  # Assuming ordered by version desc
            artifacts[artifact_type] = {
                "version": latest.version,
                "generated_at": latest.generated_at.isoformat(),
                "provider": latest.llm_provider,
                "model": latest.llm_model,
                "is_official": latest.is_official,
                "content": latest.content_snapshot,
            }
        else:
            artifacts[artifact_type] = None

    # Also get video script from dedicated table
    video_script = await video_repo.get_by_unit(unit_id)
    if video_script:
        artifacts["video_script_record"] = {
            "id": str(video_script.id),
            "script_content": video_script.script_content,
            "duration_minutes": video_script.duration_minutes,
            "tone": video_script.tone,
            "focus": video_script.focus,
            "word_count": video_script.word_count,
            "estimated_duration_seconds": video_script.estimated_duration_seconds,
        }

    return {
        "unit_id": unit_id,
        "artifacts": artifacts,
    }