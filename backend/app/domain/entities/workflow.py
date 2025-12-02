"""Workflow Domain Entity."""

from enum import StrEnum


class WorkflowType(StrEnum):
    """Types of workflows in the system."""

    CONTENT_GENERATION = "content_generation"
    QUESTION_GENERATION = "question_generation"
    EXERCISE_GENERATION = "exercise_generation"
    MOODLE_BUILD = "moodle_build"
    PDF_GENERATION = "pdf_generation"
    DRIVE_SYNC = "drive_sync"


class WorkflowStatus(StrEnum):
    """Workflow execution status."""

    PENDING = "pending"
    QUEUED = "queued"
    PROCESSING = "processing"
    COMPLETED = "completed"
    PARTIAL = "partial"
    FAILED = "failed"
    CANCELLED = "cancelled"
    RETRYING = "retrying"