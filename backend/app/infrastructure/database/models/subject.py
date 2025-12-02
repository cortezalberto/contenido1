"""Subject and Content Database Models."""

from datetime import datetime, timezone

from sqlalchemy import Boolean, DateTime, ForeignKey, Index, Integer, String, Text, func, text
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.domain.entities.subject import (
    ArtifactType,
    ContentType,
    ExerciseLevel,
    ExerciseType,
    ExplanationStyle,
    MCQDestination,
    PedagogicalApproach,
    ProgrammingLanguage,
    ResourceSource,
    ResourceType,
    SolutionInclude,
    SubjectStatus,
    TheoryStyle,
    UnitStatus,
    VideoFocus,
    VideoTone,
)
from app.infrastructure.database.base import Base, TimestampMixin


class Subject(Base, TimestampMixin):
    """Subject (course/materia) model."""

    __tablename__ = "subjects"

    name: Mapped[str] = mapped_column(String(200), nullable=False)
    code: Mapped[str] = mapped_column(String(20), nullable=False)
    career_id: Mapped[str] = mapped_column(
        UUID(as_uuid=False),
        ForeignKey("careers.id", ondelete="RESTRICT"),
        nullable=False,
    )
    num_units: Mapped[int] = mapped_column(Integer, nullable=False, default=8)
    num_partials: Mapped[int] = mapped_column(Integer, nullable=False, default=2)
    num_globals: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    year: Mapped[int | None] = mapped_column(Integer)
    semester: Mapped[int | None] = mapped_column(Integer)
    responsible: Mapped[str | None] = mapped_column(String(200))
    description: Mapped[str | None] = mapped_column(Text)
    master_prompt: Mapped[str | None] = mapped_column(Text)
    status: Mapped[str] = mapped_column(
        String(30), nullable=False, default=SubjectStatus.DRAFT
    )
    moodle_course_id: Mapped[int | None] = mapped_column(Integer)
    moodle_course_url: Mapped[str | None] = mapped_column(String(500))

    # Audit
    created_by: Mapped[str | None] = mapped_column(
        UUID(as_uuid=False),
        ForeignKey("users.id", ondelete="SET NULL"),
    )

    # Relationships
    career: Mapped["Career"] = relationship(back_populates="subjects")  # type: ignore[name-defined]
    created_by_user: Mapped["User"] = relationship(  # type: ignore[name-defined]
        back_populates="subjects",
        foreign_keys=[created_by],
    )
    units: Mapped[list["Unit"]] = relationship(
        back_populates="subject",
        cascade="all, delete-orphan",
        order_by="Unit.number",
    )
    workflows: Mapped[list["Workflow"]] = relationship(  # type: ignore[name-defined]
        back_populates="subject",
        cascade="all, delete-orphan",
    )

    __table_args__ = (
        Index("idx_subjects_career", "career_id"),
        Index("idx_subjects_status", "status"),
        Index("idx_subjects_created_by", "created_by"),
        # Composite index for common filter: created_by + status
        Index("idx_subjects_created_status", "created_by", "status"),
        # Composite index for listing by career with status filter
        Index("idx_subjects_career_status", "career_id", "status"),
        Index(
            "idx_subjects_unique_period",
            "career_id",
            "code",
            "year",
            "semester",
            unique=True,
        ),
    )

    @property
    def units_completed(self) -> int:
        """Count units with content ready."""
        return sum(1 for u in self.units if u.status == UnitStatus.CONTENT_READY)

    def __repr__(self) -> str:
        return f"<Subject {self.code}>"


class Unit(Base, TimestampMixin):
    """Unit (chapter/module) of a subject."""

    __tablename__ = "units"

    subject_id: Mapped[str] = mapped_column(
        UUID(as_uuid=False),
        ForeignKey("subjects.id", ondelete="CASCADE"),
        nullable=False,
    )
    number: Mapped[int] = mapped_column(Integer, nullable=False)
    title: Mapped[str | None] = mapped_column(String(200))
    description: Mapped[str | None] = mapped_column(Text)
    # Learning context: objectives, learning outcomes, and contents for prompt generation
    learning_context: Mapped[str | None] = mapped_column(Text)
    status: Mapped[str] = mapped_column(
        String(30), nullable=False, default=UnitStatus.EMPTY
    )
    # Revision tracking
    revision: Mapped[str] = mapped_column(String(20), nullable=False, default="REV.0")
    revision_date: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )

    # Relationships
    subject: Mapped["Subject"] = relationship(back_populates="units")
    content: Mapped["Content | None"] = relationship(
        back_populates="unit",
        uselist=False,
        cascade="all, delete-orphan",
    )
    question_bank: Mapped["QuestionBank | None"] = relationship(
        back_populates="unit",
        uselist=False,
        cascade="all, delete-orphan",
    )
    exercise_bank: Mapped["ExerciseBank | None"] = relationship(
        back_populates="unit",
        uselist=False,
        cascade="all, delete-orphan",
    )
    resources: Mapped[list["Resource"]] = relationship(
        back_populates="unit",
        cascade="all, delete-orphan",
    )
    # New relationships for criterios2
    profile: Mapped["UnitProfile | None"] = relationship(
        back_populates="unit",
        uselist=False,
        cascade="all, delete-orphan",
    )
    video_script: Mapped["VideoScript | None"] = relationship(
        back_populates="unit",
        uselist=False,
        cascade="all, delete-orphan",
    )
    generation_history: Mapped[list["GenerationHistory"]] = relationship(
        back_populates="unit",
        cascade="all, delete-orphan",
    )

    __table_args__ = (
        Index("idx_units_subject", "subject_id"),
        Index("idx_units_subject_number", "subject_id", "number", unique=True),
        # Composite index for filtering units by subject and status
        Index("idx_units_subject_status", "subject_id", "status"),
    )

    def __repr__(self) -> str:
        return f"<Unit {self.number} of {self.subject_id}>"


class Content(Base, TimestampMixin):
    """Generated tutorial content for a unit."""

    __tablename__ = "contents"

    unit_id: Mapped[str] = mapped_column(
        UUID(as_uuid=False),
        ForeignKey("units.id", ondelete="CASCADE"),
        nullable=False,
        unique=True,
    )
    # Structured content (JSON)
    structured_content: Mapped[dict | None] = mapped_column(JSONB)  # Full tutorial structure
    learning_objectives: Mapped[list | None] = mapped_column(JSONB)  # List of objectives
    sections: Mapped[list | None] = mapped_column(JSONB)  # List of content sections
    examples: Mapped[list | None] = mapped_column(JSONB)  # Applied examples
    mini_activities: Mapped[list | None] = mapped_column(JSONB)  # Self-assessment activities
    reflection_questions: Mapped[list | None] = mapped_column(JSONB)  # Reflection questions

    # Legacy/Simple content
    html_content: Mapped[str | None] = mapped_column(Text)
    markdown_content: Mapped[str | None] = mapped_column(Text)
    summary: Mapped[str | None] = mapped_column(Text)  # Final summary

    # Files
    pdf_url: Mapped[str | None] = mapped_column(String(500))
    drive_file_id: Mapped[str | None] = mapped_column(String(100))

    # Metadata
    word_count: Mapped[int | None] = mapped_column(Integer)
    num_sections: Mapped[int | None] = mapped_column(Integer)
    num_examples: Mapped[int | None] = mapped_column(Integer)
    num_objectives: Mapped[int | None] = mapped_column(Integer)
    generated_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    llm_provider: Mapped[str | None] = mapped_column(String(50))
    llm_model: Mapped[str | None] = mapped_column(String(50))
    generation_time_seconds: Mapped[int | None] = mapped_column(Integer)
    generation_config: Mapped[dict | None] = mapped_column(JSONB)  # Config used for generation
    last_edited_by: Mapped[str | None] = mapped_column(
        UUID(as_uuid=False),
        ForeignKey("users.id", ondelete="SET NULL"),
    )

    # Relationships
    unit: Mapped["Unit"] = relationship(back_populates="content")

    __table_args__ = (Index("idx_contents_unit", "unit_id"),)

    def __repr__(self) -> str:
        return f"<Content for unit {self.unit_id}>"


class QuestionBank(Base, TimestampMixin):
    """Generated multiple choice questions for a unit (Moodle format)."""

    __tablename__ = "question_banks"

    unit_id: Mapped[str] = mapped_column(
        UUID(as_uuid=False),
        ForeignKey("units.id", ondelete="CASCADE"),
        nullable=False,
        unique=True,
    )
    # Questions array with structure:
    # {stem, options[], correct_option, feedback_correct, feedback_incorrect, difficulty, topic}
    questions: Mapped[dict | list] = mapped_column(JSONB, nullable=False, default=list)

    # Stats by difficulty
    basic_count: Mapped[int] = mapped_column(Integer, default=0)
    intermediate_count: Mapped[int] = mapped_column(Integer, default=0)
    advanced_count: Mapped[int] = mapped_column(Integer, default=0)
    total_questions: Mapped[int] = mapped_column(Integer, default=0)

    # Export formats
    gift_content: Mapped[str | None] = mapped_column(Text)
    xml_content: Mapped[str | None] = mapped_column(Text)
    gift_url: Mapped[str | None] = mapped_column(String(500))
    xml_url: Mapped[str | None] = mapped_column(String(500))
    drive_file_id: Mapped[str | None] = mapped_column(String(100))

    # Generation metadata
    generated_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    llm_provider: Mapped[str | None] = mapped_column(String(50))
    llm_model: Mapped[str | None] = mapped_column(String(50))
    generation_config: Mapped[dict | None] = mapped_column(JSONB)

    # Relationships
    unit: Mapped["Unit"] = relationship(back_populates="question_bank")

    __table_args__ = (Index("idx_question_banks_unit", "unit_id"),)

    def __repr__(self) -> str:
        return f"<QuestionBank for unit {self.unit_id}>"


class ExerciseBank(Base, TimestampMixin):
    """Generated programming exercises for a unit."""

    __tablename__ = "exercise_banks"

    unit_id: Mapped[str] = mapped_column(
        UUID(as_uuid=False),
        ForeignKey("units.id", ondelete="CASCADE"),
        nullable=False,
        unique=True,
    )
    # Exercises array with structure:
    # {id, title, statement, language, level, input_example, output_example, hints[], solution, topics[]}
    exercises: Mapped[dict | list] = mapped_column(JSONB, nullable=False, default=list)

    # Configuration
    programming_language: Mapped[str] = mapped_column(
        String(30), default=ProgrammingLanguage.PYTHON
    )

    # Stats by level
    basic_count: Mapped[int] = mapped_column(Integer, default=0)
    intermediate_count: Mapped[int] = mapped_column(Integer, default=0)
    advanced_count: Mapped[int] = mapped_column(Integer, default=0)
    total_exercises: Mapped[int] = mapped_column(Integer, default=0)

    # Files
    pdf_url: Mapped[str | None] = mapped_column(String(500))
    drive_file_id: Mapped[str | None] = mapped_column(String(100))

    # Generation metadata
    generated_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    llm_provider: Mapped[str | None] = mapped_column(String(50))
    llm_model: Mapped[str | None] = mapped_column(String(50))
    generation_config: Mapped[dict | None] = mapped_column(JSONB)

    # Relationships
    unit: Mapped["Unit"] = relationship(back_populates="exercise_bank")

    __table_args__ = (Index("idx_exercise_banks_unit", "unit_id"),)

    def __repr__(self) -> str:
        return f"<ExerciseBank for unit {self.unit_id}>"


class Resource(Base, TimestampMixin):
    """Multimedia resources for a unit."""

    __tablename__ = "resources"

    unit_id: Mapped[str] = mapped_column(
        UUID(as_uuid=False),
        ForeignKey("units.id", ondelete="CASCADE"),
        nullable=False,
    )
    type: Mapped[str] = mapped_column(String(50), nullable=False)
    url: Mapped[str] = mapped_column(String(500), nullable=False)
    drive_file_id: Mapped[str | None] = mapped_column(String(100))
    source: Mapped[str] = mapped_column(
        String(50), nullable=False, default=ResourceSource.MANUAL
    )
    title: Mapped[str | None] = mapped_column(String(200))
    description: Mapped[str | None] = mapped_column(Text)
    created_by: Mapped[str | None] = mapped_column(
        UUID(as_uuid=False),
        ForeignKey("users.id", ondelete="SET NULL"),
    )

    # Relationships
    unit: Mapped["Unit"] = relationship(back_populates="resources")

    __table_args__ = (
        Index("idx_resources_unit", "unit_id"),
        Index("idx_resources_unit_type", "unit_id", "type", unique=True),
    )

    def __repr__(self) -> str:
        return f"<Resource {self.type} for unit {self.unit_id}>"


# ============================================================================
# New models for criterios2 - Unit Profile & Templates
# ============================================================================


class PromptTemplate(Base, TimestampMixin):
    """Reusable prompt templates for content generation."""

    __tablename__ = "prompt_templates"

    name: Mapped[str] = mapped_column(String(100), nullable=False)
    description: Mapped[str | None] = mapped_column(Text)

    # Scope of the template
    subject_id: Mapped[str | None] = mapped_column(
        UUID(as_uuid=False),
        ForeignKey("subjects.id", ondelete="CASCADE"),
    )
    career_id: Mapped[str | None] = mapped_column(
        UUID(as_uuid=False),
        ForeignKey("careers.id", ondelete="CASCADE"),
    )
    is_global: Mapped[bool] = mapped_column(Boolean, default=False)

    # Default configuration
    explanation_style: Mapped[str] = mapped_column(
        String(20), default=ExplanationStyle.INTERMEDIATE
    )
    pedagogical_approach: Mapped[str] = mapped_column(
        String(30), default=PedagogicalApproach.STEP_BY_STEP
    )
    content_type: Mapped[str] = mapped_column(
        String(20), default=ContentType.MIXED
    )

    # Base prompts by artifact type
    theory_prompt_base: Mapped[str | None] = mapped_column(Text)
    exercises_prompt_base: Mapped[str | None] = mapped_column(Text)
    mcq_prompt_base: Mapped[str | None] = mapped_column(Text)
    video_script_prompt_base: Mapped[str | None] = mapped_column(Text)

    # Special instructions
    special_instructions: Mapped[str | None] = mapped_column(Text)

    # Audit
    created_by: Mapped[str | None] = mapped_column(
        UUID(as_uuid=False),
        ForeignKey("users.id", ondelete="SET NULL"),
    )

    __table_args__ = (
        Index("idx_prompt_templates_subject", "subject_id"),
        Index("idx_prompt_templates_career", "career_id"),
        Index("idx_prompt_templates_global", "is_global"),
    )

    def __repr__(self) -> str:
        return f"<PromptTemplate {self.name}>"


class UnitProfile(Base, TimestampMixin):
    """AI generation profile for a unit - defines how content should be generated."""

    __tablename__ = "unit_profiles"

    unit_id: Mapped[str] = mapped_column(
        UUID(as_uuid=False),
        ForeignKey("units.id", ondelete="CASCADE"),
        nullable=False,
        unique=True,
    )

    # Pedagogical configuration
    explanation_style: Mapped[str] = mapped_column(
        String(20), nullable=False, default=ExplanationStyle.INTERMEDIATE
    )
    pedagogical_approach: Mapped[str] = mapped_column(
        String(30), nullable=False, default=PedagogicalApproach.STEP_BY_STEP
    )
    programming_language: Mapped[str | None] = mapped_column(String(20))
    content_type: Mapped[str] = mapped_column(
        String(20), nullable=False, default=ContentType.MIXED
    )

    # Theory configuration
    theory_depth: Mapped[str] = mapped_column(
        String(20), default=ExplanationStyle.INTERMEDIATE
    )
    theory_extension: Mapped[int] = mapped_column(Integer, default=10)  # pages
    theory_style: Mapped[str] = mapped_column(
        String(30), default=TheoryStyle.DIDACTIC
    )

    # Exercises configuration
    exercise_count: Mapped[int] = mapped_column(Integer, default=20)
    exercise_types: Mapped[str] = mapped_column(
        String(20), default=ExerciseType.MIXED
    )
    exercise_difficulty: Mapped[int] = mapped_column(Integer, default=2)  # 1-3
    include_solutions: Mapped[str] = mapped_column(
        String(20), default=SolutionInclude.HINTS
    )

    # MCQ configuration
    mcq_count: Mapped[int] = mapped_column(Integer, default=15)
    mcq_destination: Mapped[str] = mapped_column(
        String(20), default=MCQDestination.MOODLE
    )
    mcq_include_justification: Mapped[bool] = mapped_column(Boolean, default=True)

    # Video script configuration
    video_duration: Mapped[int] = mapped_column(Integer, default=5)  # minutes
    video_tone: Mapped[str] = mapped_column(
        String(20), default=VideoTone.APPROACHABLE
    )
    video_focus: Mapped[str] = mapped_column(
        String(30), default=VideoFocus.CONCEPTUAL
    )

    # Custom prompt (advanced mode)
    custom_prompt_base: Mapped[str | None] = mapped_column(Text)
    custom_instructions: Mapped[str | None] = mapped_column(Text)

    # Associated template
    template_id: Mapped[str | None] = mapped_column(
        UUID(as_uuid=False),
        ForeignKey("prompt_templates.id", ondelete="SET NULL"),
    )

    # Relationships
    unit: Mapped["Unit"] = relationship(back_populates="profile")
    template: Mapped["PromptTemplate | None"] = relationship()

    __table_args__ = (Index("idx_unit_profiles_unit", "unit_id"),)

    def __repr__(self) -> str:
        return f"<UnitProfile for unit {self.unit_id}>"


class VideoScript(Base, TimestampMixin):
    """Generated video script for a unit."""

    __tablename__ = "video_scripts"

    unit_id: Mapped[str] = mapped_column(
        UUID(as_uuid=False),
        ForeignKey("units.id", ondelete="CASCADE"),
        nullable=False,
        unique=True,
    )
    script_content: Mapped[str] = mapped_column(Text, nullable=False)
    duration_minutes: Mapped[int] = mapped_column(Integer, nullable=False)
    tone: Mapped[str] = mapped_column(String(20), nullable=False)
    focus: Mapped[str] = mapped_column(String(30), nullable=False)

    # Metadata
    word_count: Mapped[int | None] = mapped_column(Integer)
    estimated_duration_seconds: Mapped[int | None] = mapped_column(Integer)
    llm_provider: Mapped[str | None] = mapped_column(String(50))
    llm_model: Mapped[str | None] = mapped_column(String(50))

    # Relationships
    unit: Mapped["Unit"] = relationship(back_populates="video_script")

    __table_args__ = (Index("idx_video_scripts_unit", "unit_id"),)

    def __repr__(self) -> str:
        return f"<VideoScript for unit {self.unit_id}>"


class GenerationHistory(Base):
    """History of all generated artifacts for traceability."""

    __tablename__ = "generation_history"

    id: Mapped[str] = mapped_column(
        UUID(as_uuid=False),
        primary_key=True,
        server_default=text("gen_random_uuid()"),
    )
    unit_id: Mapped[str] = mapped_column(
        UUID(as_uuid=False),
        ForeignKey("units.id", ondelete="CASCADE"),
        nullable=False,
    )
    artifact_type: Mapped[str] = mapped_column(String(20), nullable=False)
    version: Mapped[int] = mapped_column(Integer, nullable=False, default=1)

    # Content snapshot
    content_snapshot: Mapped[dict] = mapped_column(JSONB, nullable=False)

    # Traceability
    llm_provider: Mapped[str] = mapped_column(String(20), nullable=False)
    llm_model: Mapped[str] = mapped_column(String(50), nullable=False)
    parameters_used: Mapped[dict] = mapped_column(JSONB, nullable=False)
    prompt_used: Mapped[str | None] = mapped_column(Text)

    # Status
    is_official: Mapped[bool] = mapped_column(Boolean, default=False)

    # Audit
    generated_by: Mapped[str | None] = mapped_column(
        UUID(as_uuid=False),
        ForeignKey("users.id", ondelete="SET NULL"),
    )
    generated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=text("now()"),
    )

    # Relationships
    unit: Mapped["Unit"] = relationship(back_populates="generation_history")

    __table_args__ = (
        Index("idx_generation_history_unit_artifact", "unit_id", "artifact_type"),
        Index("idx_generation_history_official", "unit_id", "artifact_type", "is_official"),
    )

    def __repr__(self) -> str:
        return f"<GenerationHistory {self.artifact_type} v{self.version} for unit {self.unit_id}>"