"""Unit Endpoints."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status

from app.api.deps import (
    CurrentUser,
    EngineerUser,
    get_unit_repository,
    get_content_repository,
    get_question_bank_repository,
    get_resource_repository,
)
from app.domain.entities.subject import ResourceType
from app.infrastructure.repositories.subject_repository import (
    ContentRepository,
    QuestionBankRepository,
    ResourceRepository,
    UnitRepository,
)
from app.schemas.subject import (
    ContentResponse,
    NotebookLMPackageResponse,
    QuestionBankResponse,
    QuestionResponse,
    ResourceCreate,
    ResourceResponse,
    UnitDetailResponse,
    UnitUpdate,
)

router = APIRouter()


# =============================================================================
# GET UNIT DETAIL
# =============================================================================


@router.get(
    "/{unit_id}",
    response_model=UnitDetailResponse,
    summary="Get unit detail",
    description="Get detailed information about a unit including content status.",
)
async def get_unit_detail(
    unit_id: str,
    _current_user: CurrentUser,
    repo: Annotated[UnitRepository, Depends(get_unit_repository)],
) -> UnitDetailResponse:
    """Get unit with full details."""
    unit = await repo.get_with_relations(unit_id)
    if not unit:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Unit not found",
        )

    resources = [
        ResourceResponse(
            id=r.id,
            unit_id=r.unit_id,
            type=r.type,
            url=r.url,
            source=r.source,
            title=r.title,
            description=r.description,
            created_at=r.created_at,
        )
        for r in unit.resources
    ]

    return UnitDetailResponse(
        id=unit.id,
        subject_id=unit.subject_id,
        number=unit.number,
        title=unit.title,
        description=unit.description,
        learning_context=unit.learning_context,
        status=unit.status,
        revision=unit.revision,
        revision_date=unit.revision_date,
        has_content=bool(unit.content),
        has_questions=bool(unit.question_bank),
        has_video=any(r.type == "video" for r in unit.resources),
        has_infographic=any(r.type == "infographic" for r in unit.resources),
        has_presentation=any(r.type == "presentation" for r in unit.resources),
        content_word_count=unit.content.word_count if unit.content else None,
        content_pdf_url=unit.content.pdf_url if unit.content else None,
        questions_count=unit.question_bank.total_questions if unit.question_bank else 0,
        questions_gift_url=unit.question_bank.gift_url if unit.question_bank else None,
        resources=resources,
        created_at=unit.created_at,
        updated_at=unit.updated_at,
    )


# =============================================================================
# UPDATE UNIT
# =============================================================================


@router.put(
    "/{unit_id}",
    response_model=UnitDetailResponse,
    summary="Update unit",
    description="Update unit title and description.",
)
async def update_unit(
    unit_id: str,
    data: UnitUpdate,
    _current_user: EngineerUser,
    repo: Annotated[UnitRepository, Depends(get_unit_repository)],
) -> UnitDetailResponse:
    """Update unit metadata."""
    unit = await repo.get_with_relations(unit_id)
    if not unit:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Unit not found",
        )

    # Check if learning_context is being updated
    learning_context_changed = (
        data.learning_context is not None
        and data.learning_context != unit.learning_context
    )

    update_data = data.model_dump(exclude_unset=True)
    await repo.update(unit, update_data)

    # Increment revision if learning_context changed
    if learning_context_changed:
        await repo.increment_revision(unit)

    unit = await repo.get_with_relations(unit_id)

    resources = [
        ResourceResponse(
            id=r.id,
            unit_id=r.unit_id,
            type=r.type,
            url=r.url,
            source=r.source,
            title=r.title,
            description=r.description,
            created_at=r.created_at,
        )
        for r in unit.resources
    ]

    return UnitDetailResponse(
        id=unit.id,
        subject_id=unit.subject_id,
        number=unit.number,
        title=unit.title,
        description=unit.description,
        learning_context=unit.learning_context,
        status=unit.status,
        revision=unit.revision,
        revision_date=unit.revision_date,
        has_content=bool(unit.content),
        has_questions=bool(unit.question_bank),
        has_video=any(r.type == "video" for r in unit.resources),
        has_infographic=any(r.type == "infographic" for r in unit.resources),
        has_presentation=any(r.type == "presentation" for r in unit.resources),
        content_word_count=unit.content.word_count if unit.content else None,
        content_pdf_url=unit.content.pdf_url if unit.content else None,
        questions_count=unit.question_bank.total_questions if unit.question_bank else 0,
        questions_gift_url=unit.question_bank.gift_url if unit.question_bank else None,
        resources=resources,
        created_at=unit.created_at,
        updated_at=unit.updated_at,
    )


# =============================================================================
# GET UNIT CONTENT
# =============================================================================


@router.get(
    "/{unit_id}/content",
    response_model=ContentResponse,
    summary="Get unit content",
    description="Get the generated content for a unit.",
)
async def get_unit_content(
    unit_id: str,
    _current_user: CurrentUser,
    unit_repo: Annotated[UnitRepository, Depends(get_unit_repository)],
    content_repo: Annotated[ContentRepository, Depends(get_content_repository)],
) -> ContentResponse:
    """Get unit's generated content."""
    if not await unit_repo.exists(unit_id):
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

    return ContentResponse.model_validate(content)


# =============================================================================
# GET UNIT QUESTIONS
# =============================================================================


@router.get(
    "/{unit_id}/questions",
    response_model=QuestionBankResponse,
    summary="Get unit questions",
    description="Get the generated questions for a unit.",
)
async def get_unit_questions(
    unit_id: str,
    _current_user: CurrentUser,
    unit_repo: Annotated[UnitRepository, Depends(get_unit_repository)],
    qb_repo: Annotated[QuestionBankRepository, Depends(get_question_bank_repository)],
) -> QuestionBankResponse:
    """Get unit's generated questions."""
    if not await unit_repo.exists(unit_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Unit not found",
        )

    qb = await qb_repo.get_by_unit(unit_id)
    if not qb:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Questions not generated yet",
        )

    # Parse questions from JSONB
    questions = [
        QuestionResponse(
            index=i,
            text=q.get("text", ""),
            type=q.get("type", "multiple_choice"),
            options=q.get("options"),
            correct_answer=q.get("correct_answer", 0),
            difficulty=q.get("difficulty", "medium"),
            explanation=q.get("explanation"),
        )
        for i, q in enumerate(qb.questions)
    ]

    return QuestionBankResponse(
        id=qb.id,
        unit_id=qb.unit_id,
        questions=questions,
        total_questions=qb.total_questions,
        gift_url=qb.gift_url,
        xml_url=qb.xml_url,
        generated_at=qb.generated_at,
        created_at=qb.created_at,
        updated_at=qb.updated_at,
    )


# =============================================================================
# GET UNIT RESOURCES
# =============================================================================


@router.get(
    "/{unit_id}/resources",
    response_model=list[ResourceResponse],
    summary="Get unit resources",
    description="Get all multimedia resources for a unit.",
)
async def get_unit_resources(
    unit_id: str,
    _current_user: CurrentUser,
    unit_repo: Annotated[UnitRepository, Depends(get_unit_repository)],
    resource_repo: Annotated[ResourceRepository, Depends(get_resource_repository)],
) -> list[ResourceResponse]:
    """Get unit's multimedia resources."""
    if not await unit_repo.exists(unit_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Unit not found",
        )

    resources = await resource_repo.get_by_unit(unit_id)
    return [ResourceResponse.model_validate(r) for r in resources]


# =============================================================================
# HU-015: ADD/UPDATE RESOURCE (Human-in-the-loop)
# =============================================================================


@router.post(
    "/{unit_id}/resources",
    response_model=ResourceResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Add or update resource",
    description="Register a multimedia resource URL for a unit.",
)
async def add_unit_resource(
    unit_id: str,
    data: ResourceCreate,
    current_user: EngineerUser,
    unit_repo: Annotated[UnitRepository, Depends(get_unit_repository)],
    resource_repo: Annotated[ResourceRepository, Depends(get_resource_repository)],
) -> ResourceResponse:
    """
    Add or update a resource for a unit.

    - **type**: Resource type (video, infographic, presentation, gamma_pdf)
    - **url**: Resource URL
    - **source**: Source (notebooklm, gamma, canva, manual)
    - **title**: Title (optional)
    - **description**: Description (optional)
    """
    if not await unit_repo.exists(unit_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Unit not found",
        )

    resource_data = data.model_dump()
    resource_data["created_by"] = current_user.id

    resource = await resource_repo.create_or_update(
        unit_id=unit_id,
        resource_type=data.type,
        data=resource_data,
    )

    return ResourceResponse.model_validate(resource)


# =============================================================================
# HU-015: GET NOTEBOOKLM PACKAGE
# =============================================================================


@router.get(
    "/{unit_id}/notebooklm-package",
    response_model=NotebookLMPackageResponse,
    summary="Get NotebookLM package",
    description="Get prepared content for generating video in NotebookLM.",
)
async def get_notebooklm_package(
    unit_id: str,
    _current_user: CurrentUser,
    unit_repo: Annotated[UnitRepository, Depends(get_unit_repository)],
    content_repo: Annotated[ContentRepository, Depends(get_content_repository)],
) -> NotebookLMPackageResponse:
    """Get NotebookLM preparation package for a unit."""
    unit = await unit_repo.get_with_relations(unit_id)
    if not unit:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Unit not found",
        )

    content = await content_repo.get_by_unit(unit_id)
    if not content or not content.pdf_url:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Content not generated yet. Generate content first.",
        )

    # Generate suggested script and prompt
    suggested_script = f"""
Guion sugerido para video de la Unidad {unit.number}: {unit.title or 'Sin titulo'}

1. Introduccion (30 segundos)
   - Presentar el tema de la unidad
   - Mencionar los objetivos de aprendizaje

2. Desarrollo del contenido (5-7 minutos)
   - Explicar los conceptos principales
   - Usar ejemplos practicos
   - Incluir analogias para facilitar comprension

3. Resumen y cierre (1 minuto)
   - Recapitular puntos clave
   - Mencionar recursos adicionales
   - Invitar a completar actividades
    """.strip()

    notebooklm_prompt = f"""
Genera un video educativo basado en el siguiente PDF.
El video debe:
- Durar entre 5 y 10 minutos
- Tener un tono academico pero accesible
- Incluir ejemplos practicos
- Estructurarse con introduccion, desarrollo y cierre
- Ser apropiado para estudiantes universitarios

Tema: Unidad {unit.number} - {unit.title or 'Contenido de la unidad'}
    """.strip()

    instructions = [
        "1. Descarga el PDF desde el enlace proporcionado",
        "2. Ingresa a NotebookLM (notebooklm.google.com)",
        "3. Crea un nuevo notebook y sube el PDF",
        "4. Usa la funcion 'Audio Overview' para generar el podcast/video",
        "5. Personaliza el estilo si es necesario",
        "6. Descarga el audio generado",
        "7. Opcionalmente, crea un video con el audio y slides",
        "8. Sube el resultado a Google Drive",
        "9. Registra la URL en esta aplicacion usando el boton 'Agregar Recurso'",
    ]

    return NotebookLMPackageResponse(
        unit_id=unit.id,
        unit_title=unit.title,
        pdf_url=content.pdf_url,
        suggested_script=suggested_script,
        notebooklm_prompt=notebooklm_prompt,
        instructions=instructions,
    )