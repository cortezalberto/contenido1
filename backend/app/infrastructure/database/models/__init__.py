"""Database Models - Import all models here for Alembic."""

from app.infrastructure.database.models.user import EmailVerification, User
from app.infrastructure.database.models.academic import Career, Faculty, University
from app.infrastructure.database.models.subject import (
    Content,
    ExerciseBank,
    GenerationHistory,
    PromptTemplate,
    QuestionBank,
    Resource,
    Subject,
    Unit,
    UnitProfile,
    VideoScript,
)
from app.infrastructure.database.models.workflow import Workflow

__all__ = [
    "User",
    "EmailVerification",
    "University",
    "Faculty",
    "Career",
    "Subject",
    "Unit",
    "Content",
    "QuestionBank",
    "ExerciseBank",
    "Resource",
    "Workflow",
    # New models for criterios2
    "UnitProfile",
    "PromptTemplate",
    "VideoScript",
    "GenerationHistory",
]