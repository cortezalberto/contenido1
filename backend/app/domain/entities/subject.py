"""Subject Domain Entity."""

from enum import StrEnum


class SubjectStatus(StrEnum):
    """Subject status in the content generation workflow."""

    DRAFT = "draft"
    PROMPT_DEFINED = "prompt_defined"
    GENERATING = "generating"
    CONTENT_READY = "content_ready"
    QUESTIONS_READY = "questions_ready"
    RESOURCES_PENDING = "resources_pending"
    READY = "ready"
    PUBLISHED = "published"
    GENERATION_FAILED = "generation_failed"


class UnitStatus(StrEnum):
    """Unit status in content generation."""

    EMPTY = "empty"
    GENERATING = "generating"
    CONTENT_READY = "content_ready"
    QUESTIONS_READY = "questions_ready"
    RESOURCES_PENDING = "resources_pending"
    COMPLETE = "complete"
    FAILED = "failed"


class ResourceType(StrEnum):
    """Types of multimedia resources."""

    VIDEO = "video"
    INFOGRAPHIC = "infographic"
    PRESENTATION = "presentation"
    GAMMA_PDF = "gamma_pdf"


class ResourceSource(StrEnum):
    """Source of multimedia resources."""

    NOTEBOOKLM = "notebooklm"
    GAMMA = "gamma"
    CANVA = "canva"
    MANUAL = "manual"


class QuestionType(StrEnum):
    """Types of questions for assessments."""

    MULTIPLE_CHOICE = "multiple_choice"
    TRUE_FALSE = "true_false"
    SHORT_ANSWER = "short_answer"
    ESSAY = "essay"
    MATCHING = "matching"


class QuestionDifficulty(StrEnum):
    """Question difficulty levels."""

    EASY = "easy"
    MEDIUM = "medium"
    HARD = "hard"


class ExportFormat(StrEnum):
    """Export formats for questions."""

    GIFT = "gift"
    XML = "xml"
    AIKEN = "aiken"


class ExerciseLevel(StrEnum):
    """Exercise difficulty levels."""

    BASIC = "basic"
    INTERMEDIATE = "intermediate"
    ADVANCED = "advanced"


class ProgrammingLanguage(StrEnum):
    """Supported programming languages for exercises."""

    PYTHON = "python"
    JAVA = "java"
    JAVASCRIPT = "javascript"
    C = "c"
    CPP = "cpp"
    CSHARP = "csharp"
    PSEUDOCODE = "pseudocode"


# ============================================================================
# Unit Profile Enums (criterios2)
# ============================================================================


class ExplanationStyle(StrEnum):
    """Explanation style for generated content."""

    BASIC = "basic"  # Para ingresantes
    INTERMEDIATE = "intermediate"  # Nivel medio
    ADVANCED = "advanced"  # Tecnico/avanzado


class PedagogicalApproach(StrEnum):
    """Pedagogical approach for content generation."""

    STEP_BY_STEP = "step_by_step"  # Paso a paso con ejemplos
    THEORETICAL = "theoretical"  # Mas teorico/conceptual
    EXAM_PREP = "exam_prep"  # Preparacion para parcial/examen


class ContentType(StrEnum):
    """Type of content for the unit."""

    PROGRAMMING = "programming"  # Contenido de programacion
    THEORETICAL = "theoretical"  # Contenido teorico puro
    MIXED = "mixed"  # Mixto


class TheoryStyle(StrEnum):
    """Writing style for theory content."""

    FORMAL = "formal"  # Estilo academico formal
    DIDACTIC = "didactic"  # Estilo didactico/amigable
    EXAMPLES_FOCUSED = "examples_focused"  # Enfocado en ejemplos paso a paso


class ExerciseType(StrEnum):
    """Types of exercises to generate."""

    CONCEPTUAL = "conceptual"  # Ejercicios conceptuales
    CODING = "coding"  # Ejercicios de codificacion
    MIXED = "mixed"  # Mixtos


class SolutionInclude(StrEnum):
    """Whether to include solutions in exercises."""

    YES = "yes"  # Incluir solucion completa
    NO = "no"  # Sin solucion
    HINTS = "hints"  # Solo pistas


class MCQDestination(StrEnum):
    """Destination format for multiple choice questions."""

    GOOGLE_FORMS = "google_forms"
    MOODLE = "moodle"
    PAPER = "paper"


class VideoTone(StrEnum):
    """Tone for video script generation."""

    FORMAL = "formal"  # Docente formal
    APPROACHABLE = "approachable"  # Cercano/amigable
    MOTIVATIONAL = "motivational"  # Motivacional


class VideoFocus(StrEnum):
    """Focus of the video script."""

    CONCEPTUAL = "conceptual"  # Explicacion conceptual
    PRACTICAL = "practical"  # Ejemplo practico
    REVIEW = "review"  # Resumen para repaso


class ArtifactType(StrEnum):
    """Types of artifacts that can be generated."""

    THEORY = "theory"
    EXERCISES = "exercises"
    MCQ = "mcq"
    VIDEO_SCRIPT = "video_script"