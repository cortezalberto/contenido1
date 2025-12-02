"""OpenAI LLM Client Implementation."""

import json
import logging
from typing import Any

import httpx

from app.infrastructure.external.llm.base import BaseLLMClient, LLMResponse

logger = logging.getLogger(__name__)

OPENAI_API_URL = "https://api.openai.com/v1/chat/completions"
DEFAULT_MODEL = "gpt-4o"


class OpenAIClient(BaseLLMClient):
    """OpenAI API client for text generation."""

    provider = "openai"

    def __init__(self, api_key: str, model: str | None = None):
        """
        Initialize OpenAI client.

        Args:
            api_key: OpenAI API key
            model: Model to use (default: gpt-4o)
        """
        super().__init__(api_key, model or DEFAULT_MODEL)
        self._client = httpx.AsyncClient(
            headers={
                "Authorization": f"Bearer {api_key}",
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
        """Generate text using OpenAI API."""
        messages = []

        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})

        messages.append({"role": "user", "content": prompt})

        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
            **kwargs,
        }

        try:
            logger.info(f"Sending request to OpenAI ({self.model})")
            response = await self._client.post(OPENAI_API_URL, json=payload)
            response.raise_for_status()
            data = response.json()

            choice = data["choices"][0]
            usage = data.get("usage", {})

            return LLMResponse(
                content=choice["message"]["content"],
                model=data.get("model", self.model),
                provider=self.provider,
                usage={
                    "input_tokens": usage.get("prompt_tokens", 0),
                    "output_tokens": usage.get("completion_tokens", 0),
                },
                finish_reason=choice.get("finish_reason"),
                raw_response=data,
            )

        except httpx.HTTPStatusError as e:
            logger.error(f"OpenAI API error: {e.response.status_code} - {e.response.text}")
            raise
        except Exception as e:
            logger.error(f"OpenAI request failed: {e}")
            raise

    async def generate_structured(
        self,
        prompt: str,
        schema: dict[str, Any],
        system_prompt: str | None = None,
        temperature: float = 0.3,
        **kwargs: Any,
    ) -> dict[str, Any]:
        """Generate structured JSON output using OpenAI."""
        # Enhance system prompt for JSON output
        json_system = system_prompt or ""
        json_system += "\n\nYou must respond with valid JSON matching the provided schema."

        enhanced_prompt = f"""{prompt}

Expected JSON schema:
```json
{json.dumps(schema, indent=2)}
```

Respond ONLY with valid JSON, no additional text."""

        response = await self.generate(
            prompt=enhanced_prompt,
            system_prompt=json_system,
            temperature=temperature,
            response_format={"type": "json_object"},
            **kwargs,
        )

        try:
            return json.loads(response.content)
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse OpenAI JSON response: {e}")
            logger.debug(f"Raw response: {response.content}")
            raise ValueError(f"Invalid JSON response from OpenAI: {e}")

    async def close(self) -> None:
        """Close the HTTP client."""
        await self._client.aclose()