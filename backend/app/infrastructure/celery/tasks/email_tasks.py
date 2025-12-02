"""Email Celery Tasks."""

import logging
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

from celery import shared_task

from app.config import settings
from app.infrastructure.email.templates import (
    render_verification_email,
    render_password_reset_email,
    render_workflow_notification_email,
    render_role_change_email,
)

logger = logging.getLogger(__name__)


@shared_task(bind=True, max_retries=3, default_retry_delay=30)
def send_email_task(
    self,
    to_email: str,
    subject: str,
    body_html: str,
    body_text: str | None = None,
) -> dict:
    """
    Send an email asynchronously.

    Args:
        to_email: Recipient email address
        subject: Email subject
        body_html: HTML body content
        body_text: Optional plain text body (fallback)
    """
    logger.info(f"Sending email to {to_email}: {subject}")

    if not settings.smtp_host:
        logger.warning("SMTP not configured, skipping email send")
        return {"status": "skipped", "reason": "SMTP not configured"}

    try:
        msg = MIMEMultipart("alternative")
        msg["Subject"] = subject
        msg["From"] = settings.smtp_from_email
        msg["To"] = to_email

        if body_text:
            part1 = MIMEText(body_text, "plain")
            msg.attach(part1)

        part2 = MIMEText(body_html, "html")
        msg.attach(part2)

        with smtplib.SMTP(settings.smtp_host, settings.smtp_port) as server:
            if settings.smtp_tls:
                server.starttls()
            if settings.smtp_user and settings.smtp_password:
                server.login(settings.smtp_user, settings.smtp_password)
            server.sendmail(settings.smtp_from_email, to_email, msg.as_string())

        logger.info(f"Email sent successfully to {to_email}")
        return {"status": "sent", "to": to_email}

    except smtplib.SMTPException as e:
        logger.error(f"Failed to send email to {to_email}: {e}")
        raise self.retry(exc=e)


@shared_task(bind=True, max_retries=3, default_retry_delay=30)
def send_verification_email_task(
    self,
    to_email: str,
    verification_token: str,
    user_name: str,
) -> dict:
    """Send email verification link."""
    logger.info(f"Sending verification email to {to_email}")

    verification_url = (
        f"{settings.frontend_url}/verify-email?token={verification_token}"
    )

    template = render_verification_email(user_name, verification_url)
    return send_email_task(to_email, template.subject, template.html, template.text)


@shared_task(bind=True, max_retries=3, default_retry_delay=30)
def send_password_reset_email_task(
    self,
    to_email: str,
    reset_token: str,
    user_name: str,
) -> dict:
    """Send password reset link."""
    logger.info(f"Sending password reset email to {to_email}")

    reset_url = f"{settings.frontend_url}/reset-password?token={reset_token}"

    template = render_password_reset_email(user_name, reset_url)
    return send_email_task(to_email, template.subject, template.html, template.text)


@shared_task(bind=True, max_retries=2)
def send_workflow_notification_task(
    self,
    to_email: str,
    user_name: str,
    workflow_type: str,
    workflow_status: str,
    subject_name: str,
    details: dict | None = None,
) -> dict:
    """Send workflow completion/failure notification."""
    logger.info(f"Sending workflow notification to {to_email}")

    template = render_workflow_notification_email(
        user_name, workflow_type, workflow_status, subject_name, details
    )
    return send_email_task(to_email, template.subject, template.html, template.text)


@shared_task(bind=True, max_retries=3, default_retry_delay=30)
def send_role_change_notification_task(
    self,
    to_email: str,
    user_name: str,
    old_role: str,
    new_role: str,
) -> dict:
    """Send notification about role change."""
    logger.info(f"Sending role change notification to {to_email}")

    template = render_role_change_email(user_name, old_role, new_role)
    return send_email_task(to_email, template.subject, template.html, template.text)


@shared_task(bind=True, max_retries=2)
def cleanup_expired_tokens(self) -> dict:
    """
    Cleanup expired verification and refresh tokens.

    This is a periodic task scheduled in Celery Beat.
    Note: This runs as a synchronous task but uses async code internally.
    """
    import asyncio

    from app.infrastructure.database.session import sessionmanager
    from app.infrastructure.repositories.user_repository import (
        EmailVerificationRepository,
        RefreshTokenRepository,
    )

    logger.info("Starting cleanup of expired tokens")

    async def _cleanup() -> tuple[int, int]:
        """Run the async cleanup operations."""
        # Initialize session manager if not already done
        from app.config import settings

        if not sessionmanager._engine:
            sessionmanager.init(settings.database_url)

        async with sessionmanager.session() as session:
            email_repo = EmailVerificationRepository(session)
            refresh_repo = RefreshTokenRepository(session)

            deleted_verification = await email_repo.delete_expired()
            deleted_refresh = await refresh_repo.delete_expired()

            return deleted_verification, deleted_refresh

    try:
        deleted_verification, deleted_refresh = asyncio.run(_cleanup())

        logger.info(
            f"Token cleanup completed: {deleted_verification} verification tokens, "
            f"{deleted_refresh} refresh tokens deleted"
        )

        return {
            "status": "completed",
            "deleted_verification_tokens": deleted_verification,
            "deleted_refresh_tokens": deleted_refresh,
        }
    except Exception as e:
        logger.error(f"Token cleanup failed: {e}")
        return {
            "status": "failed",
            "error": str(e),
        }


@shared_task(bind=True, max_retries=1)
def check_stale_workflows(self, stale_threshold_hours: int = 1) -> dict:
    """
    Check for stale workflows and mark them as failed.

    This is a periodic task scheduled in Celery Beat.
    Workflows are considered stale if they've been running for too long.

    Args:
        stale_threshold_hours: Hours after which a workflow is considered stale
    """
    import asyncio

    from app.infrastructure.database.session import sessionmanager
    from app.infrastructure.repositories.workflow_repository import WorkflowRepository

    logger.info("Checking for stale workflows")

    async def _check_stale() -> tuple[int, int]:
        """Run the async stale workflow check."""
        from app.config import settings

        if not sessionmanager._engine:
            sessionmanager.init(settings.database_url)

        async with sessionmanager.session() as session:
            workflow_repo = WorkflowRepository(session)

            stale_workflows = await workflow_repo.get_stale_workflows(
                stale_threshold_hours=stale_threshold_hours
            )

            marked_count = 0
            for workflow in stale_workflows:
                await workflow_repo.mark_as_stale(workflow)
                marked_count += 1

                # Log the stale workflow
                logger.warning(
                    f"Marked workflow {workflow.id} as stale "
                    f"(type: {workflow.type}, subject: {workflow.subject_id})"
                )

            return len(stale_workflows), marked_count

    try:
        found, marked = asyncio.run(_check_stale())

        logger.info(
            f"Stale workflow check completed: {found} found, {marked} marked as failed"
        )

        return {
            "status": "completed",
            "stale_workflows_found": found,
            "workflows_marked_failed": marked,
        }
    except Exception as e:
        logger.error(f"Stale workflow check failed: {e}")
        return {
            "status": "failed",
            "error": str(e),
        }