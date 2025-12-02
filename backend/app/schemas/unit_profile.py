"""Pydantic schemas for Unit Profile and related entities (criterios2)."""

from datetime import datetime
from typing import Literal, Optional
from uuid import UUID

from pydantic import Field

from app.schemas.base import BaseSchema


# ============================================================================
# Unit Profile Schemas
# ============================================================================


class UnitProfileBase(BaseSchema):
    """Base schema for unit profile."""

    # Pedagogical configuration
    explanation_style: Literal["basic", "intermediate", "advanced"] = "intermediate"
    pedagogical_approach: Literal["step_by_step", "theoretical", "exam_prep"] = (
        "step_by_step"
    )
    programming_language: Optional[str] = None
    content_type: Literal["programming", "theoretical", "mixed"] = "mixed"


class UnitProfileCreate(UnitProfileBase):
    """Schema for creating/updating a unit profile."""

    # Theory configuration
    theory_depth: Literal["basic", "intermediate", "advanced"] = "intermediate"
    theory_extension: int = Field(default=10, ge=5, le=30, description="Target pages")
    theory_style: Literal["formal", "didactic", "examples_focused"] = "didactic"

    # Exercises configuration
    exercise_count: int = Field(default=20, ge=5, le=50)
    exercise_types: Literal["conceptual", "coding", "mixed"] = "mixed"
    exercise_difficulty: int = Field(default=2, ge=1, le=3)
    include_solutions: Literal["yes", "no", "hints"] = "hints"

    # MCQ configuration
    mcq_count: int = Field(default=15, ge=5, le=30)
    mcq_destination: Literal["google_forms", "moodle", "paper"] = "moodle"
    mcq_include_justification: bool = True

    # Video script configuration
    video_duration: int = Field(default=5, ge=3, le=15, description="Minutes")
    video_tone: Literal["formal", "approachable", "motivational"] = "approachable"
    video_focus: Literal["conceptual", "practical", "review"] = "conceptual"

    # Custom prompt (advanced mode)
    custom_prompt_base: Optional[str] = None
    custom_instructions: Optional[str] = None
    template_id: Optional[UUID] = None


class UnitProfileResponse(UnitProfileCreate):
    """Schema for unit profile response."""

    id: UUID
    unit_id: UUID
    created_at: datetime
    updated_at: datetime


class UnitProfileUpdate(BaseSchema):
    """Schema for partial update of unit profile."""

    explanation_style: Optional[Literal["basic", "intermediate", "advanced"]] = None
    pedagogical_approach: Optional[
        Literal["step_by_step", "theoretical", "exam_prep"]
    ] = None
    programming_language: Optional[str] = None
    content_type: Optional[Literal["programming", "theoretical", "mixed"]] = None

    theory_depth: Optional[Literal["basic", "intermediate", "advanced"]] = None
    theory_extension: Optional[int] = Field(default=None, ge=5, le=30)
    theory_style: Optional[Literal["formal", "didactic", "examples_focused"]] = None

    exercise_count: Optional[int] = Field(default=None, ge=5, le=50)
    exercise_types: Optional[Literal["conceptual", "coding", "mixed"]] = None
    exercise_difficulty: Optional[int] = Field(default=None, ge=1, le=3)
    include_solutions: Optional[Literal["yes", "no", "hints"]] = None

    mcq_count: Optional[int] = Field(default=None, ge=5, le=30)
    mcq_destination: Optional[Literal["google_forms", "moodle", "paper"]] = None
    mcq_include_justification: Optional[bool] = None

    video_duration: Optional[int] = Field(default=None, ge=3, le=15)
    video_tone: Optional[Literal["formal", "approachable", "motivational"]] = None
    video_focus: Optional[Literal["conceptual", "practical", "review"]] = None

    custom_prompt_base: Optional[str] = None
    custom_instructions: Optional[str] = None
    template_id: Optional[UUID] = None


# ============================================================================
# Prompt Template Schemas
# ============================================================================


class PromptTemplateBase(BaseSchema):
    """Base schema for prompt template."""

    name: str = Field(..., min_length=1, max_length=100)
    description: Optional[str] = None

    # Default configuration
    explanation_style: Literal["basic", "intermediate", "advanced"] = "intermediate"
    pedagogical_approach: Literal["step_by_step", "theoretical", "exam_prep"] = (
        "step_by_step"
    )
    content_type: Literal["programming", "theoretical", "mixed"] = "mixed"


class PromptTemplateCreate(PromptTemplateBase):
    """Schema for creating a prompt template."""

    # Scope
    subject_id: Optional[UUID] = None
    career_id: Optional[UUID] = None
    is_global: bool = False

    # Base prompts by artifact type
    theory_prompt_base: Optional[str] = None
    exercises_prompt_base: Optional[str] = None
    mcq_prompt_base: Optional[str] = None
    video_script_prompt_base: Optional[str] = None

    # Special instructions
    special_instructions: Optional[str] = None


class PromptTemplateResponse(PromptTemplateCreate):
    """Schema for prompt template response."""

    id: UUID
    created_by: Optional[UUID] = None
    created_at: datetime
    updated_at: datetime


class PromptTemplateUpdate(BaseSchema):
    """Schema for partial update of prompt template."""

    name: Optional[str] = Field(default=None, min_length=1, max_length=100)
    description: Optional[str] = None

    explanation_style: Optional[Literal["basic", "intermediate", "advanced"]] = None
    pedagogical_approach: Optional[
        Literal["step_by_step", "theoretical", "exam_prep"]
    ] = None
    content_type: Optional[Literal["programming", "theoretical", "mixed"]] = None

    theory_prompt_base: Optional[str] = None
    exercises_prompt_base: Optional[str] = None
    mcq_prompt_base: Optional[str] = None
    video_script_prompt_base: Optional[str] = None

    special_instructions: Optional[str] = None


class PromptTemplateListResponse(BaseSchema):
    """Schema for list of prompt templates."""

    items: list[PromptTemplateResponse]
    total: int


# ============================================================================
# Video Script Schemas
# ============================================================================


class VideoScriptConfig(BaseSchema):
    """Configuration for video script generation."""

    duration_minutes: int = Field(default=5, ge=3, le=15)
    tone: Literal["formal", "approachable", "motivational"] = "approachable"
    focus: Literal["conceptual", "practical", "review"] = "conceptual"
    custom_instructions: Optional[str] = None


class VideoScriptCreate(BaseSchema):
    """Schema for creating a video script."""

    script_content: str
    duration_minutes: int = Field(default=5, ge=3, le=15)
    tone: Literal["formal", "approachable", "motivational"] = "approachable"
    focus: Literal["conceptual", "practical", "review"] = "conceptual"
    word_count: Optional[int] = None
    estimated_duration_seconds: Optional[int] = None
    llm_provider: Optional[str] = None
    llm_model: Optional[str] = None


class VideoScriptUpdate(BaseSchema):
    """Schema for partial update of a video script."""

    script_content: Optional[str] = None
    duration_minutes: Optional[int] = Field(default=None, ge=3, le=15)
    tone: Optional[Literal["formal", "approachable", "motivational"]] = None
    focus: Optional[Literal["conceptual", "practical", "review"]] = None
    word_count: Optional[int] = None
    estimated_duration_seconds: Optional[int] = None


class VideoScriptResponse(BaseSchema):
    """Schema for video script response."""

    id: UUID
    unit_id: UUID
    script_content: str
    duration_minutes: int
    tone: str
    focus: str
    word_count: Optional[int] = None
    estimated_duration_seconds: Optional[int] = None
    llm_provider: Optional[str] = None
    llm_model: Optional[str] = None
    created_at: datetime
    updated_at: datetime


# ============================================================================
# Generation History Schemas
# ============================================================================


class GenerationHistoryCreate(BaseSchema):
    """Schema for creating a generation history entry."""

    artifact_type: Literal["theory", "exercises", "mcq", "video_script"]
    content_snapshot: dict
    llm_provider: str
    llm_model: str
    parameters_used: dict
    prompt_used: Optional[str] = None


class GenerationHistoryResponse(BaseSchema):
    """Schema for generation history entry."""

    id: UUID
    unit_id: UUID
    artifact_type: Literal["theory", "exercises", "mcq", "video_script"]
    version: int
    content_snapshot: dict
    llm_provider: str
    llm_model: str
    parameters_used: dict
    prompt_used: Optional[str] = None
    is_official: bool
    generated_by: Optional[UUID] = None
    generated_at: datetime


class GenerationHistoryListResponse(BaseSchema):
    """Schema for list of generation history entries."""

    items: list[GenerationHistoryResponse]
    total: int


class MarkOfficialRequest(BaseSchema):
    """Schema for marking a history entry as official."""

    is_official: bool = True