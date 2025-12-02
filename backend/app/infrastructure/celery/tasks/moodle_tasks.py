"""Moodle Integration Celery Tasks."""

import logging

from celery import shared_task

from app.config import settings
from app.infrastructure.celery.utils.secure_http import SecureHTTPError, post_to_n8n

logger = logging.getLogger(__name__)


@shared_task(
    bind=True,
    max_retries=3,
    default_retry_delay=120,
    autoretry_for=(SecureHTTPError,),
)
def build_moodle_course_task(
    self,
    subject_id: str,
    workflow_id: str,
    config: dict,
) -> dict:
    """
    Build a complete Moodle course.

    Config includes:
    - course_category_id: Moodle category
    - template_id: Course template
    - update_existing: Whether to update existing course

    NOTE: Moodle credentials are NOT sent in the payload for security.
    n8n should retrieve Moodle credentials from its own secure configuration.
    """
    logger.info(f"Starting Moodle course build for subject {subject_id}")

    if not settings.n8n_webhook_base_url:
        return {"status": "skipped", "reason": "n8n not configured"}

    if not settings.n8n_api_key:
        logger.error("n8n API key not configured")
        return {"status": "error", "reason": "n8n API key not configured"}

    # SECURITY: Do NOT include moodle_ws_token in payload
    # n8n should have its own secure configuration for Moodle credentials
    payload = {
        "workflow_id": workflow_id,
        "subject_id": subject_id,
        "config": config,
        "callback_url": f"{settings.app_name}/api/v1/webhooks/n8n/moodle-built",
        "moodle_config": {
            "base_url": settings.moodle_base_url,
            # ws_token intentionally omitted - n8n should use its own credentials
        },
    }

    try:
        webhook_url = (
            f"{settings.n8n_webhook_base_url}/{settings.n8n_workflow_build_moodle}"
        )
        post_to_n8n(
            webhook_url=webhook_url,
            payload=payload,
            api_key=settings.n8n_api_key,
            timeout=60.0,
        )
        logger.info(f"Moodle build request sent to n8n for subject {subject_id}")
        return {"status": "dispatched"}
    except SecureHTTPError as e:
        raise self.retry(exc=e)


@shared_task(bind=True, max_retries=2)
def sync_moodle_course_task(self, subject_id: str) -> dict:
    """Sync changes to existing Moodle course."""
    logger.info(f"Syncing Moodle course for subject {subject_id}")

    # In production, this would:
    # 1. Get current course state from Moodle
    # 2. Compare with local content
    # 3. Update only changed sections/resources

    return {"status": "completed", "subject_id": subject_id}


@shared_task(bind=True, max_retries=2)
def import_questions_to_moodle_task(
    self,
    unit_id: str,
    moodle_course_id: int,
) -> dict:
    """Import questions to Moodle question bank."""
    logger.info(f"Importing questions for unit {unit_id} to course {moodle_course_id}")

    # In production, this would use Moodle WS to:
    # 1. Create question category
    # 2. Import GIFT/XML file
    # 3. Optionally create quiz

    return {"status": "completed", "unit_id": unit_id}