"""Domain Constants.

Centralized constants for status labels, colors, and mappings used
across the application for consistent UI representation.
"""

from typing import Final

from app.domain.entities.subject import SubjectStatus, UnitStatus
from app.domain.entities.workflow import WorkflowStatus, WorkflowType

# =============================================================================
# Status Colors (for email templates and UI)
# =============================================================================

STATUS_COLORS: Final[dict[str, str]] = {
    # Workflow status colors
    "completed": "#10B981",  # Green
    "success": "#10B981",    # Green
    "failed": "#EF4444",     # Red
    "error": "#EF4444",      # Red
    "running": "#3B82F6",    # Blue
    "processing": "#3B82F6", # Blue
    "pending": "#6B7280",    # Gray
    "cancelled": "#9CA3AF",  # Light gray
    # Subject status colors
    "draft": "#6B7280",      # Gray
    "prompt_defined": "#F59E0B", # Yellow/Amber
    "generating": "#3B82F6",  # Blue
    "content_ready": "#10B981", # Green
    "questions_ready": "#10B981", # Green
    "resources_pending": "#F59E0B", # Yellow
    "ready": "#10B981",      # Green
    "published": "#8B5CF6",   # Purple
    "generation_failed": "#EF4444", # Red
}

# =============================================================================
# Status Labels (Spanish)
# =============================================================================

WORKFLOW_STATUS_LABELS: Final[dict[WorkflowStatus, str]] = {
    WorkflowStatus.PENDING: "Pendiente",
    WorkflowStatus.QUEUED: "En cola",
    WorkflowStatus.PROCESSING: "Procesando",
    WorkflowStatus.COMPLETED: "Completado",
    WorkflowStatus.PARTIAL: "Parcial",
    WorkflowStatus.FAILED: "Fallido",
    WorkflowStatus.CANCELLED: "Cancelado",
    WorkflowStatus.RETRYING: "Reintentando",
}

SUBJECT_STATUS_LABELS: Final[dict[SubjectStatus, str]] = {
    SubjectStatus.DRAFT: "Borrador",
    SubjectStatus.PROMPT_DEFINED: "Prompt definido",
    SubjectStatus.GENERATING: "Generando",
    SubjectStatus.CONTENT_READY: "Contenido listo",
    SubjectStatus.QUESTIONS_READY: "Preguntas listas",
    SubjectStatus.RESOURCES_PENDING: "Recursos pendientes",
    SubjectStatus.READY: "Listo",
    SubjectStatus.PUBLISHED: "Publicado",
    SubjectStatus.GENERATION_FAILED: "Generación fallida",
}

UNIT_STATUS_LABELS: Final[dict[UnitStatus, str]] = {
    UnitStatus.EMPTY: "Vacío",
    UnitStatus.GENERATING: "Generando",
    UnitStatus.CONTENT_READY: "Contenido listo",
    UnitStatus.QUESTIONS_READY: "Preguntas listas",
    UnitStatus.RESOURCES_PENDING: "Recursos pendientes",
    UnitStatus.COMPLETE: "Completo",
    UnitStatus.FAILED: "Fallido",
}

# =============================================================================
# Workflow Type Labels
# =============================================================================

WORKFLOW_TYPE_LABELS: Final[dict[WorkflowType, str]] = {
    WorkflowType.CONTENT_GENERATION: "Generación de Contenido",
    WorkflowType.QUESTION_GENERATION: "Generación de Preguntas",
    WorkflowType.EXERCISE_GENERATION: "Generación de Ejercicios",
    WorkflowType.PDF_GENERATION: "Generación de PDF",
    WorkflowType.MOODLE_BUILD: "Construcción Moodle",
    WorkflowType.DRIVE_SYNC: "Sincronización Drive",
}

# =============================================================================
# Helper Functions
# =============================================================================


def get_status_color(status: str) -> str:
    """Get hex color for a status string."""
    return STATUS_COLORS.get(status.lower(), "#6B7280")


def get_workflow_status_label(status: WorkflowStatus) -> str:
    """Get Spanish label for workflow status."""
    return WORKFLOW_STATUS_LABELS.get(status, str(status.value))


def get_subject_status_label(status: SubjectStatus) -> str:
    """Get Spanish label for subject status."""
    return SUBJECT_STATUS_LABELS.get(status, str(status.value))


def get_unit_status_label(status: UnitStatus) -> str:
    """Get Spanish label for unit status."""
    return UNIT_STATUS_LABELS.get(status, str(status.value))


def get_workflow_type_label(wf_type: WorkflowType) -> str:
    """Get Spanish label for workflow type."""
    return WORKFLOW_TYPE_LABELS.get(wf_type, str(wf_type.value))
