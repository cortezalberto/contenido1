"""Celery Application Configuration."""

from celery import Celery

from app.config import settings

celery_app = Celery(
    "aula_ai",
    broker=settings.celery_broker_url,
    backend=settings.celery_broker_url,
    include=[
        "app.infrastructure.celery.tasks.content_tasks",
        "app.infrastructure.celery.tasks.question_tasks",
        "app.infrastructure.celery.tasks.moodle_tasks",
        "app.infrastructure.celery.tasks.email_tasks",
    ],
)

# Celery configuration
celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    # Task settings
    task_track_started=True,
    task_time_limit=600,  # 10 minutes hard limit
    task_soft_time_limit=540,  # 9 minutes soft limit
    # Retry settings
    task_default_retry_delay=60,  # 1 minute
    task_max_retries=3,
    # Rate limiting
    task_annotations={
        "app.infrastructure.celery.tasks.content_tasks.*": {
            "rate_limit": "10/m"
        },
        "app.infrastructure.celery.tasks.question_tasks.*": {
            "rate_limit": "20/m"
        },
    },
    # Worker settings
    worker_prefetch_multiplier=1,
    worker_concurrency=4,
    # Beat schedule (periodic tasks)
    beat_schedule={
        "cleanup-expired-tokens": {
            "task": "app.infrastructure.celery.tasks.email_tasks.cleanup_expired_tokens",
            "schedule": 3600.0,  # Every hour
        },
        "check-stale-workflows": {
            "task": "app.infrastructure.celery.tasks.email_tasks.check_stale_workflows",
            "schedule": 300.0,  # Every 5 minutes
        },
    },
)