"""Subject and Unit Schemas."""

from datetime import datetime

from pydantic import BaseModel, Field

from app.domain.entities.subject import (
    ExerciseLevel,
    ExportFormat,
    ProgrammingLanguage,
    QuestionDifficulty,
    QuestionType,
    ResourceSource,
    ResourceType,
    SubjectStatus,
    UnitStatus,
)
from app.schemas.base import BaseSchema


# =============================================================================
# SUBJECT SCHEMAS
# =============================================================================


class SubjectCreate(BaseModel):
    """Schema for creating a subject."""

    name: str = Field(..., min_length=1, max_length=200)
    code: str = Field(..., min_length=1, max_length=20, pattern=r"^[A-Z0-9_-]+$")
    career_id: str
    # num_units removed - units created separately
    num_partials: int = Field(default=2, ge=0, le=10)
    num_globals: int = Field(default=1, ge=0, le=5)
    year: int | None = Field(None, ge=2020, le=2100)
    semester: int | None = Field(None, ge=1, le=2)
    responsible: str | None = Field(None, max_length=200)
    description: str | None = None


class SubjectUpdate(BaseModel):
    """Schema for updating a subject."""

    name: str | None = Field(None, min_length=1, max_length=200)
    code: str | None = Field(None, min_length=1, max_length=20)
    num_partials: int | None = Field(None, ge=0, le=10)
    num_globals: int | None = Field(None, ge=0, le=5)
    year: int | None = Field(None, ge=2020, le=2100)
    semester: int | None = Field(None, ge=1, le=2)
    responsible: str | None = Field(None, max_length=200)
    description: str | None = None


class SubjectPromptUpdate(BaseModel):
    """Schema for updating subject's master prompt."""

    master_prompt: str = Field(..., min_length=100, max_length=50000)


class UnitsReorderRequest(BaseModel):
    """Schema for reordering units within a subject."""

    unit_ids: list[str] = Field(
        ...,
        min_length=1,
        description="Ordered list of unit IDs representing the new order",
    )


class SubjectResponse(BaseSchema):
    """Full subject response."""

    id: str
    name: str
    code: str
    career_id: str
    career_name: str | None = None
    faculty_name: str | None = None
    university_name: str | None = None
    num_units: int
    num_partials: int
    num_globals: int
    year: int | None
    semester: int | None
    responsible: str | None
    description: str | None
    master_prompt: str | None
    status: SubjectStatus
    moodle_course_id: int | None
    moodle_course_url: str | None
    units_completed: int = 0
    created_by: str | None
    created_at: datetime
    updated_at: datetime


class SubjectListResponse(BaseSchema):
    """Subject list item response."""

    id: str
    name: str
    code: str
    career_name: str | None = None
    faculty_name: str | None = None
    university_name: str | None = None
    status: SubjectStatus
    num_units: int
    units_completed: int = 0
    has_prompt: bool = False
    has_questions: bool = False
    moodle_course_url: str | None
    updated_at: datetime


class SubjectStatusResponse(BaseSchema):
    """Subject generation status response."""

    id: str
    status: SubjectStatus
    units_total: int
    units_with_content: int
    units_with_questions: int
    units_with_resources: int
    moodle_built: bool
    active_workflow_id: str | None = None


# =============================================================================
# UNIT SCHEMAS
# =============================================================================



class UnitCreate(BaseModel):
    """Schema for creating a unit."""

    title: str = Field(..., min_length=1, max_length=200)
    description: str | None = None

class UnitUpdate(BaseModel):
    """Schema for updating a unit."""

    title: str | None = Field(None, max_length=200)
    description: str | None = None
    learning_context: str | None = None


class UnitResponse(BaseSchema):
    """Unit response."""

    id: str
    subject_id: str
    number: int
    title: str | None
    description: str | None
    learning_context: str | None = None
    status: UnitStatus
    revision: str = "REV.0"
    revision_date: datetime | None = None
    has_content: bool = False
    has_questions: bool = False
    has_exercises: bool = False
    has_video: bool = False
    has_infographic: bool = False
    has_presentation: bool = False
    created_at: datetime
    updated_at: datetime


class UnitDetailResponse(UnitResponse):
    """Detailed unit response with content info."""

    content_word_count: int | None = None
    content_pdf_url: str | None = None
    content_num_sections: int | None = None
    content_num_objectives: int | None = None
    questions_count: int = 0
    questions_basic_count: int = 0
    questions_intermediate_count: int = 0
    questions_advanced_count: int = 0
    questions_gift_url: str | None = None
    exercises_count: int = 0
    exercises_basic_count: int = 0
    exercises_intermediate_count: int = 0
    exercises_advanced_count: int = 0
    exercises_language: str | None = None
    exercises_pdf_url: str | None = None
    resources: list["ResourceResponse"] = []


# =============================================================================
# CONTENT SCHEMAS
# =============================================================================


class ContentSectionSchema(BaseModel):
    """Schema for a content section."""

    title: str
    content: str
    order: int = 0


class ContentExampleSchema(BaseModel):
    """Schema for an applied example."""

    title: str
    context: str
    explanation: str
    code: str | None = None


class MiniActivitySchema(BaseModel):
    """Schema for a mini self-assessment activity."""

    question: str
    type: str = "reflection"  # reflection, short_answer, fill_blank
    hint: str | None = None
    answer: str | None = None


class ContentGenerationConfig(BaseModel):
    """Configuration for content generation."""

    include_objectives: bool = True
    num_objectives: int = Field(default=5, ge=3, le=10)
    include_examples: bool = True
    num_examples: int = Field(default=3, ge=1, le=6)
    include_mini_activities: bool = True
    num_mini_activities: int = Field(default=3, ge=1, le=6)
    include_reflection_questions: bool = True
    num_reflection_questions: int = Field(default=3, ge=2, le=6)
    include_summary: bool = True
    tone: str = Field(default="academic", description="academic, friendly, technical")
    custom_instructions: str | None = None


class ContentResponse(BaseSchema):
    """Content response."""

    id: str
    unit_id: str
    # Structured content
    learning_objectives: list[str] | None = None
    sections: list[ContentSectionSchema] | None = None
    examples: list[ContentExampleSchema] | None = None
    mini_activities: list[MiniActivitySchema] | None = None
    reflection_questions: list[str] | None = None
    summary: str | None = None
    # Legacy content
    html_content: str | None = None
    markdown_content: str | None = None
    # Files
    pdf_url: str | None = None
    # Metadata
    word_count: int | None = None
    num_sections: int | None = None
    num_examples: int | None = None
    num_objectives: int | None = None
    generated_at: datetime | None = None
    llm_provider: str | None = None
    llm_model: str | None = None
    generation_time_seconds: int | None = None
    created_at: datetime
    updated_at: datetime


class ContentUpdate(BaseModel):
    """Schema for updating content."""

    learning_objectives: list[str] | None = None
    sections: list[ContentSectionSchema] | None = None
    examples: list[ContentExampleSchema] | None = None
    mini_activities: list[MiniActivitySchema] | None = None
    reflection_questions: list[str] | None = None
    summary: str | None = None
    html_content: str | None = None
    markdown_content: str | None = None
    regenerate_pdf: bool = True


# =============================================================================
# QUESTION SCHEMAS
# =============================================================================


class QuestionGenerationConfig(BaseModel):
    """Configuration for question generation."""

    quantity: int = Field(default=20, ge=5, le=50)
    types: list[QuestionType] = Field(
        default=[QuestionType.MULTIPLE_CHOICE]
    )
    basic_count: int = Field(default=6, ge=0, le=20, description="Number of basic questions")
    intermediate_count: int = Field(default=8, ge=0, le=20, description="Number of intermediate questions")
    advanced_count: int = Field(default=6, ge=0, le=20, description="Number of advanced questions")
    include_feedback: bool = True
    export_format: ExportFormat = Field(default=ExportFormat.GIFT)
    custom_instructions: str | None = None


class MoodleQuestionSchema(BaseModel):
    """Schema for a single Moodle question following the criterios format."""

    stem: str = Field(..., description="Question text/enunciado")
    options: list[str] = Field(..., min_length=2, max_length=6, description="Answer options")
    correct_option: int = Field(..., ge=0, description="Index of correct option (0-based)")
    feedback_correct: str | None = Field(None, description="Feedback for correct answer")
    feedback_incorrect: str | None = Field(None, description="Feedback for incorrect answer")
    difficulty: str = Field(..., description="basic, intermediate, or advanced")
    topic: str = Field(..., description="Topic/concept the question covers")


class QuestionResponse(BaseSchema):
    """Individual question response (legacy format)."""

    index: int
    text: str
    type: QuestionType
    options: list[str] | None = None
    correct_answer: str | int
    difficulty: QuestionDifficulty
    explanation: str | None = None


class QuestionBankResponse(BaseSchema):
    """Question bank response."""

    id: str
    unit_id: str
    questions: list[MoodleQuestionSchema] | list[dict]
    total_questions: int
    basic_count: int = 0
    intermediate_count: int = 0
    advanced_count: int = 0
    gift_content: str | None = None
    xml_content: str | None = None
    gift_url: str | None = None
    xml_url: str | None = None
    generated_at: datetime | None = None
    llm_provider: str | None = None
    llm_model: str | None = None
    created_at: datetime
    updated_at: datetime


class QuestionUpdate(BaseModel):
    """Schema for updating a single question."""

    stem: str | None = None
    options: list[str] | None = None
    correct_option: int | None = None
    feedback_correct: str | None = None
    feedback_incorrect: str | None = None
    difficulty: str | None = None
    topic: str | None = None


# =============================================================================
# EXERCISE SCHEMAS
# =============================================================================


class ExerciseGenerationConfig(BaseModel):
    """Configuration for exercise generation."""

    programming_language: ProgrammingLanguage = Field(default=ProgrammingLanguage.PYTHON)
    total_exercises: int = Field(default=10, ge=3, le=30)
    basic_count: int = Field(default=4, ge=0, le=15, description="Number of basic exercises")
    intermediate_count: int = Field(default=4, ge=0, le=15, description="Number of intermediate exercises")
    advanced_count: int = Field(default=2, ge=0, le=10, description="Number of advanced exercises")
    include_hints: bool = True
    include_solutions: bool = True
    custom_instructions: str | None = None


class ExerciseSchema(BaseModel):
    """Schema for a single programming exercise following the criterios format."""

    id: str | None = None
    title: str = Field(..., description="Exercise title")
    statement: str = Field(..., description="Problem statement/enunciado")
    language: str = Field(..., description="Programming language (python, java, etc.)")
    level: str = Field(..., description="Difficulty level: basic, intermediate, advanced")
    input_example: str | None = Field(None, description="Example input")
    output_example: str | None = Field(None, description="Expected output")
    hints: list[str] = Field(default_factory=list, description="Progressive hints")
    solution: str | None = Field(None, description="Proposed solution code")
    topics: list[str] = Field(default_factory=list, description="Topics covered (lists, OOP, recursion...)")


class ExerciseBankResponse(BaseSchema):
    """Exercise bank response."""

    id: str
    unit_id: str
    exercises: list[ExerciseSchema] | list[dict]
    programming_language: str
    total_exercises: int
    basic_count: int = 0
    intermediate_count: int = 0
    advanced_count: int = 0
    pdf_url: str | None = None
    generated_at: datetime | None = None
    llm_provider: str | None = None
    llm_model: str | None = None
    created_at: datetime
    updated_at: datetime


class ExerciseUpdate(BaseModel):
    """Schema for updating a single exercise."""

    title: str | None = None
    statement: str | None = None
    language: str | None = None
    level: str | None = None
    input_example: str | None = None
    output_example: str | None = None
    hints: list[str] | None = None
    solution: str | None = None
    topics: list[str] | None = None


# =============================================================================
# RESOURCE SCHEMAS
# =============================================================================


class ResourceCreate(BaseModel):
    """Schema for creating a resource."""

    type: ResourceType
    url: str = Field(..., max_length=500)
    source: ResourceSource = Field(default=ResourceSource.MANUAL)
    title: str | None = Field(None, max_length=200)
    description: str | None = None


class ResourceResponse(BaseSchema):
    """Resource response."""

    id: str
    unit_id: str
    type: ResourceType
    url: str
    source: ResourceSource
    title: str | None
    description: str | None
    created_at: datetime


class NotebookLMPackageResponse(BaseSchema):
    """NotebookLM preparation package response."""

    unit_id: str
    unit_title: str | None
    pdf_url: str | None
    suggested_script: str
    notebooklm_prompt: str
    instructions: list[str]


# Update forward references
UnitDetailResponse.model_rebuild()