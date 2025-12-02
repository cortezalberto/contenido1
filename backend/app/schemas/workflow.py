"""Workflow Schemas."""

from datetime import datetime

from pydantic import BaseModel, Field

from app.domain.entities.workflow import WorkflowStatus, WorkflowType
from app.schemas.base import BaseSchema


class WorkflowResponse(BaseSchema):
    """Workflow response."""

    id: str
    subject_id: str
    type: WorkflowType
    status: WorkflowStatus
    started_at: datetime | None
    completed_at: datetime | None
    progress_percent: int
    error_message: str | None
    retry_count: int
    created_at: datetime


class WorkflowDetailResponse(WorkflowResponse):
    """Detailed workflow response."""

    metadata: dict | None
    n8n_execution_id: str | None
    subject_name: str | None = None


class WorkflowStatusResponse(BaseSchema):
    """Workflow status polling response."""

    id: str
    status: WorkflowStatus
    progress_percent: int
    error_message: str | None
    is_in_progress: bool
    can_retry: bool


# =============================================================================
# CONTENT GENERATION
# =============================================================================


class GenerateContentRequest(BaseModel):
    """Request to start content generation."""

    llm_provider: str | None = None
    llm_model: str | None = None


class GenerateContentResponse(BaseSchema):
    """Response when content generation starts."""

    workflow_id: str
    message: str = "Content generation started"
    estimated_time_minutes: int = 10


# =============================================================================
# QUESTION GENERATION
# =============================================================================


class GenerateQuestionsRequest(BaseModel):
    """Request to generate questions for a unit."""

    quantity: int = Field(default=20, ge=5, le=50)
    types: list[str] = Field(default=["multiple_choice", "true_false"])
    difficulty_distribution: dict[str, int] = Field(
        default={"easy": 30, "medium": 50, "hard": 20}
    )
    format: str = Field(default="gift")
    custom_instructions: str | None = None


class GenerateQuestionsResponse(BaseSchema):
    """Response when question generation starts."""

    workflow_id: str
    message: str = "Question generation started"


class BulkGenerateQuestionsResponse(BaseSchema):
    """Response when bulk question generation starts for all units."""

    subject_id: str
    workflows: list[dict]  # [{unit_id, unit_number, workflow_id}]
    total_units: int
    message: str = "Bulk question generation started"


# =============================================================================
# EXERCISE GENERATION
# =============================================================================


class GenerateExercisesRequest(BaseModel):
    """Request to generate exercises for a unit."""

    programming_language: str = Field(default="python")
    total_exercises: int = Field(default=10, ge=3, le=30)
    basic_count: int = Field(default=4, ge=0, le=15)
    intermediate_count: int = Field(default=4, ge=0, le=15)
    advanced_count: int = Field(default=2, ge=0, le=10)
    include_hints: bool = True
    include_solutions: bool = True
    custom_instructions: str | None = None


class GenerateExercisesResponse(BaseSchema):
    """Response when exercise generation starts."""

    workflow_id: str
    message: str = "Exercise generation started"


class BulkGenerateExercisesResponse(BaseSchema):
    """Response when bulk exercise generation starts for all units."""

    subject_id: str
    workflows: list[dict]  # [{unit_id, unit_number, workflow_id}]
    total_units: int
    message: str = "Bulk exercise generation started"


# =============================================================================
# MOODLE BUILD
# =============================================================================


class BuildMoodleRequest(BaseModel):
    """Request to build Moodle course."""

    course_category_id: int | None = None
    template_id: str | None = None
    update_existing: bool = False


class BuildMoodleResponse(BaseSchema):
    """Response when Moodle build starts."""

    workflow_id: str
    message: str = "Moodle course build started"


class MoodleStatusResponse(BaseSchema):
    """Moodle course status response."""

    subject_id: str
    moodle_course_id: int | None
    moodle_course_url: str | None
    build_status: str
    last_build_at: datetime | None
    last_build_workflow_id: str | None
    sections: list[dict] | None = None


# =============================================================================
# N8N WEBHOOK CALLBACKS
# =============================================================================


class N8NContentGeneratedCallback(BaseModel):
    """Callback payload from n8n when content is generated."""

    workflow_id: str
    status: str  # "success", "partial", "failed"
    units: list[dict] = []  # [{number, title, html_content, pdf_url, drive_id}]
    errors: list[dict] = []  # [{unit_number, error_message}]


class N8NQuestionsGeneratedCallback(BaseModel):
    """Callback payload from n8n when questions are generated."""

    workflow_id: str
    unit_id: str
    status: str
    questions: list[dict] = []
    gift_content: str | None = None
    gift_url: str | None = None
    drive_file_id: str | None = None
    error_message: str | None = None


class N8NMoodleBuiltCallback(BaseModel):
    """Callback payload from n8n when Moodle course is built."""

    workflow_id: str
    status: str
    moodle_course_id: int | None = None
    moodle_course_url: str | None = None
    sections_created: list[dict] = []
    quizzes_imported: list[dict] = []
    errors: list[dict] = []


class N8NExercisesGeneratedCallback(BaseModel):
    """Callback payload from n8n when exercises are generated."""

    workflow_id: str
    unit_id: str
    status: str
    exercises: list[dict] = []
    programming_language: str | None = None
    pdf_url: str | None = None
    drive_file_id: str | None = None
    error_message: str | None = None