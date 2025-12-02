"""n8n Webhook Client for workflow orchestration."""

import hashlib
import hmac
from dataclasses import dataclass
from enum import Enum
from typing import Any

import httpx
from tenacity import retry, stop_after_attempt, wait_exponential

from app.config import settings


class N8NWorkflowType(str, Enum):
    """Available n8n workflow types."""

    GENERATE_CONTENT = "generate_content"
    GENERATE_QUESTIONS = "generate_questions"
    BUILD_MOODLE = "build_moodle"


@dataclass
class N8NWebhookResponse:
    """Response from n8n webhook."""

    success: bool
    execution_id: str | None = None
    message: str | None = None
    data: dict[str, Any] | None = None


class N8NClientError(Exception):
    """Exception raised for n8n client errors."""

    pass


class N8NClient:
    """Client for interacting with n8n webhooks."""

    def __init__(
        self,
        base_url: str | None = None,
        api_key: str | None = None,
        webhook_secret: str | None = None,
        timeout: float = 30.0,
    ) -> None:
        """Initialize the n8n client."""
        self.base_url = base_url or settings.n8n_webhook_base_url
        self.api_key = api_key or settings.n8n_api_key
        self.webhook_secret = webhook_secret or settings.n8n_webhook_secret
        self.timeout = timeout

        self._workflow_ids = {
            N8NWorkflowType.GENERATE_CONTENT: settings.n8n_workflow_generate_content,
            N8NWorkflowType.GENERATE_QUESTIONS: settings.n8n_workflow_generate_questions,
            N8NWorkflowType.BUILD_MOODLE: settings.n8n_workflow_build_moodle,
        }

    def _get_headers(self) -> dict[str, str]:
        """Get headers for n8n requests."""
        headers = {
            "Content-Type": "application/json",
            "Accept": "application/json",
        }
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"
        return headers

    def get_workflow_url(self, workflow_type: N8NWorkflowType) -> str:
        """Get the webhook URL for a specific workflow type."""
        workflow_id = self._workflow_ids.get(workflow_type)
        if not workflow_id:
            raise N8NClientError(f"Workflow ID not configured for {workflow_type}")
        if not self.base_url:
            raise N8NClientError("n8n webhook base URL not configured")
        return f"{self.base_url}/{workflow_id}"

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=1, max=10),
        reraise=True,
    )
    async def trigger_workflow(
        self,
        workflow_type: N8NWorkflowType,
        payload: dict[str, Any],
        callback_url: str | None = None,
    ) -> N8NWebhookResponse:
        """Trigger an n8n workflow via webhook."""
        url = self.get_workflow_url(workflow_type)

        if callback_url:
            payload["callback_url"] = callback_url

        async with httpx.AsyncClient(timeout=self.timeout) as client:
            try:
                response = await client.post(
                    url,
                    json=payload,
                    headers=self._get_headers(),
                )
                response.raise_for_status()

                data = response.json()
                return N8NWebhookResponse(
                    success=True,
                    execution_id=data.get("executionId"),
                    message="Workflow triggered successfully",
                    data=data,
                )

            except httpx.HTTPStatusError as e:
                raise N8NClientError(
                    f"n8n webhook returned status {e.response.status_code}: {e.response.text}"
                )
            except httpx.RequestError as e:
                raise N8NClientError(f"Failed to connect to n8n: {str(e)}")

    async def trigger_content_generation(
        self,
        subject_id: str,
        subject_name: str,
        master_prompt: str,
        num_units: int,
        callback_url: str,
    ) -> N8NWebhookResponse:
        """Trigger content generation workflow."""
        payload = {
            "subject_id": subject_id,
            "subject_name": subject_name,
            "master_prompt": master_prompt,
            "num_units": num_units,
        }
        return await self.trigger_workflow(
            N8NWorkflowType.GENERATE_CONTENT,
            payload,
            callback_url,
        )

    async def trigger_question_generation(
        self,
        unit_id: str,
        unit_title: str,
        content: str,
        num_questions: int,
        question_types: list[str],
        callback_url: str,
    ) -> N8NWebhookResponse:
        """Trigger question generation workflow."""
        payload = {
            "unit_id": unit_id,
            "unit_title": unit_title,
            "content": content,
            "num_questions": num_questions,
            "question_types": question_types,
        }
        return await self.trigger_workflow(
            N8NWorkflowType.GENERATE_QUESTIONS,
            payload,
            callback_url,
        )

    async def trigger_moodle_build(
        self,
        subject_id: str,
        subject_name: str,
        subject_code: str,
        units: list[dict[str, Any]],
        callback_url: str,
    ) -> N8NWebhookResponse:
        """Trigger Moodle course build workflow."""
        payload = {
            "subject_id": subject_id,
            "subject_name": subject_name,
            "subject_code": subject_code,
            "units": units,
        }
        return await self.trigger_workflow(
            N8NWorkflowType.BUILD_MOODLE,
            payload,
            callback_url,
        )

    def verify_webhook_signature(
        self,
        payload: bytes,
        signature: str,
    ) -> bool:
        """Verify the HMAC signature of an incoming webhook."""
        if not self.webhook_secret:
            return True  # Skip verification if no secret configured

        expected_signature = hmac.new(
            self.webhook_secret.encode(),
            payload,
            hashlib.sha256,
        ).hexdigest()

        return hmac.compare_digest(expected_signature, signature)


def get_n8n_client() -> N8NClient:
    """Get an n8n client instance."""
    return N8NClient()