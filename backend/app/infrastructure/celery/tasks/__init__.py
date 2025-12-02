"""Celery Tasks.

This module exports all Celery tasks for the application.
"""

from app.infrastructure.celery.tasks.content_tasks import (
    generate_content_task,
    regenerate_pdf_task,
    regenerate_unit_content_task,
)
from app.infrastructure.celery.tasks.email_tasks import (
    check_stale_workflows,
    cleanup_expired_tokens,
    send_email_task,
    send_password_reset_email_task,
    send_verification_email_task,
    send_workflow_notification_task,
)
from app.infrastructure.celery.tasks.moodle_tasks import (
    build_moodle_course_task,
    import_questions_to_moodle_task,
    sync_moodle_course_task,
)
from app.infrastructure.celery.tasks.question_tasks import (
    convert_questions_to_gift,
    generate_questions_task,
    regenerate_gift_task,
)
from app.infrastructure.celery.tasks.exercise_tasks import (
    generate_exercises_task,
)

__all__ = [
    # Content tasks
    "generate_content_task",
    "regenerate_unit_content_task",
    "regenerate_pdf_task",
    # Question tasks
    "generate_questions_task",
    "regenerate_gift_task",
    "convert_questions_to_gift",
    # Exercise tasks
    "generate_exercises_task",
    # Moodle tasks
    "build_moodle_course_task",
    "sync_moodle_course_task",
    "import_questions_to_moodle_task",
    # Email tasks
    "send_email_task",
    "send_verification_email_task",
    "send_password_reset_email_task",
    "send_workflow_notification_task",
    # Periodic tasks
    "cleanup_expired_tokens",
    "check_stale_workflows",
]