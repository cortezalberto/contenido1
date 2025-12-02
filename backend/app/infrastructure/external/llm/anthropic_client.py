"""Anthropic LLM Client Implementation."""

import json
import logging
from typing import Any

import httpx

from app.infrastructure.external.llm.base import BaseLLMClient, LLMResponse

logger = logging.getLogger(__name__)

ANTHROPIC_API_URL = "https://api.anthropic.com/v1/messages"
DEFAULT_MODEL = "claude-sonnet-4-20250514"
API_VERSION = "2023-06-01"


class AnthropicClient(BaseLLMClient):
    """Anthropic API client for Claude models."""

    provider = "anthropic"

    def __init__(self, api_key: str, model: str | None = None):
        """
        Initialize Anthropic client.

        Args:
            api_key: Anthropic API key
            model: Model to use (default: claude-3-5-sonnet-20241022)
        """
        super().__init__(api_key, model or DEFAULT_MODEL)
        self._client = httpx.AsyncClient(
            headers={
                "x-api-key": api_key,
                "anthropic-version": API_VERSION,
                "Content-Type": "application/json",
            },
            timeout=120.0,
        )

    async def generate(
        self,
        prompt: str,
        system_prompt: str | None = None,
        temperature: float = 0.7,
        max_tokens: int = 4096,
        **kwargs: Any,
    ) -> LLMResponse:
        """Generate text using Anthropic API."""
        messages = [{"role": "user", "content": prompt}]

        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
        }

        if system_prompt:
            payload["system"] = system_prompt

        # Add any additional kwargs
        payload.update(kwargs)

        try:
            logger.info(f"Sending request to Anthropic ({self.model})")
            response = await self._client.post(ANTHROPIC_API_URL, json=payload)
            response.raise_for_status()
            data = response.json()

            # Extract content from response
            content_blocks = data.get("content", [])
            text_content = ""
            for block in content_blocks:
                if block.get("type") == "text":
                    text_content += block.get("text", "")

            usage = data.get("usage", {})

            return LLMResponse(
                content=text_content,
                model=data.get("model", self.model),
                provider=self.provider,
                usage={
                    "input_tokens": usage.get("input_tokens", 0),
                    "output_tokens": usage.get("output_tokens", 0),
                },
                finish_reason=data.get("stop_reason"),
                raw_response=data,
            )

        except httpx.HTTPStatusError as e:
            logger.error(
                f"Anthropic API error: {e.response.status_code} - {e.response.text}"
            )
            raise
        except Exception as e:
            logger.error(f"Anthropic request failed: {e}")
            raise

    async def generate_structured(
        self,
        prompt: str,
        schema: dict[str, Any],
        system_prompt: str | None = None,
        temperature: float = 0.3,
        **kwargs: Any,
    ) -> dict[str, Any]:
        """Generate structured JSON output using Anthropic."""
        # Claude doesn't have native JSON mode, so we prompt for it
        json_system = system_prompt or ""
        json_system += """

IMPORTANT: You must respond with ONLY valid JSON, no additional text or explanation.
Do not include markdown code blocks. Just the raw JSON object."""

        enhanced_prompt = f"""{prompt}

Expected JSON schema:
{json.dumps(schema, indent=2)}

Remember: Respond with ONLY the JSON object, nothing else."""

        response = await self.generate(
            prompt=enhanced_prompt,
            system_prompt=json_system,
            temperature=temperature,
            **kwargs,
        )

        # Clean up response (remove any markdown if present)
        content = response.content.strip()
        if content.startswith("```"):
            # Remove markdown code blocks
            lines = content.split("\n")
            content = "\n".join(
                line for line in lines if not line.startswith("```")
            )

        try:
            return json.loads(content)
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse Anthropic JSON response: {e}")
            logger.debug(f"Raw response: {response.content}")
            raise ValueError(f"Invalid JSON response from Anthropic: {e}")

    async def close(self) -> None:
        """Close the HTTP client."""
        await self._client.aclose()