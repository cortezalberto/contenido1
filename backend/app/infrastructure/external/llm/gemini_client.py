"""Google Gemini LLM Client."""

import asyncio
import json
import logging
import re
from typing import Any

import google.generativeai as genai
from google.api_core import exceptions as google_exceptions

from app.infrastructure.external.llm.base import BaseLLMClient, LLMResponse

logger = logging.getLogger(__name__)

# Retry configuration
MAX_RETRIES = 3
INITIAL_BACKOFF_SECONDS = 1.0
BACKOFF_MULTIPLIER = 2.0


class GeminiClient(BaseLLMClient):
    """Client for Google Gemini API."""

    provider = "gemini"
    DEFAULT_MODEL = "gemini-2.0-flash"

    def __init__(self, api_key: str, model: str | None = None):
        """
        Initialize Gemini client.

        Args:
            api_key: Google API key
            model: Model name (default: gemini-1.5-flash)
        """
        super().__init__(api_key, model or self.DEFAULT_MODEL)
        genai.configure(api_key=api_key)
        self._model = genai.GenerativeModel(self.model)

    def _sync_generate(
        self,
        full_prompt: str,
        generation_config: genai.GenerationConfig,
    ) -> Any:
        """
        Synchronous generation call - to be run in a thread pool.

        Args:
            full_prompt: The complete prompt to send
            generation_config: Gemini generation configuration

        Returns:
            Raw Gemini response
        """
        return self._model.generate_content(
            full_prompt,
            generation_config=generation_config,
        )

    async def generate(
        self,
        prompt: str,
        system_prompt: str | None = None,
        temperature: float = 0.7,
        max_tokens: int = 4096,
        **kwargs: Any,
    ) -> LLMResponse:
        """
        Generate text completion using Gemini.

        Args:
            prompt: User prompt/message
            system_prompt: System prompt (optional)
            temperature: Sampling temperature (0-1)
            max_tokens: Maximum tokens to generate
            **kwargs: Additional parameters

        Returns:
            LLMResponse with generated content
        """
        # Build the full prompt with system prompt if provided
        full_prompt = prompt
        if system_prompt:
            full_prompt = f"{system_prompt}\n\n{prompt}"

        # Configure generation settings
        generation_config = genai.GenerationConfig(
            temperature=temperature,
            max_output_tokens=max_tokens,
        )

        # Retry loop with exponential backoff
        last_exception: Exception | None = None
        backoff = INITIAL_BACKOFF_SECONDS

        for attempt in range(MAX_RETRIES + 1):
            try:
                # Run sync call in thread pool to avoid blocking event loop
                response = await asyncio.to_thread(
                    self._sync_generate,
                    full_prompt,
                    generation_config,
                )

                # Extract usage metadata
                usage = {
                    "input_tokens": response.usage_metadata.prompt_token_count if response.usage_metadata else 0,
                    "output_tokens": response.usage_metadata.candidates_token_count if response.usage_metadata else 0,
                }

                return LLMResponse(
                    content=response.text,
                    model=self.model,
                    provider=self.provider,
                    usage=usage,
                    finish_reason=response.candidates[0].finish_reason.name if response.candidates else None,
                    raw_response={"text": response.text},
                )

            except google_exceptions.ResourceExhausted as e:
                # Rate limit error - retry with backoff
                last_exception = e
                if attempt < MAX_RETRIES:
                    logger.warning(
                        f"Gemini rate limit hit (attempt {attempt + 1}/{MAX_RETRIES + 1}). "
                        f"Retrying in {backoff:.1f}s..."
                    )
                    await asyncio.sleep(backoff)
                    backoff *= BACKOFF_MULTIPLIER
                else:
                    logger.error(f"Gemini rate limit exceeded after {MAX_RETRIES + 1} attempts")
                    raise

            except google_exceptions.InvalidArgument as e:
                # Bad request - don't retry
                logger.error(f"Gemini invalid argument error: {e}")
                raise

            except google_exceptions.PermissionDenied as e:
                # Auth error - don't retry
                logger.error(f"Gemini permission denied (check API key): {e}")
                raise

            except google_exceptions.NotFound as e:
                # Model not found - don't retry
                logger.error(f"Gemini model not found: {e}")
                raise

            except Exception as e:
                # Other errors - retry for transient issues
                last_exception = e
                if attempt < MAX_RETRIES:
                    logger.warning(
                        f"Gemini API error (attempt {attempt + 1}/{MAX_RETRIES + 1}): {e}. "
                        f"Retrying in {backoff:.1f}s..."
                    )
                    await asyncio.sleep(backoff)
                    backoff *= BACKOFF_MULTIPLIER
                else:
                    logger.error(f"Gemini API error after {MAX_RETRIES + 1} attempts: {e}")
                    raise

        # Should not reach here, but just in case
        if last_exception:
            raise last_exception
        raise RuntimeError("Unexpected error in Gemini generate")

    async def generate_structured(
        self,
        prompt: str,
        schema: dict[str, Any],
        system_prompt: str | None = None,
        temperature: float = 0.3,
        **kwargs: Any,
    ) -> dict[str, Any]:
        """
        Generate structured output matching a JSON schema.

        Args:
            prompt: User prompt/message
            schema: JSON schema for the expected output
            system_prompt: System prompt (optional)
            temperature: Sampling temperature
            **kwargs: Additional parameters

        Returns:
            Parsed JSON matching the schema
        """
        # Add JSON instruction to the prompt
        json_instruction = f"""
Responde ÚNICAMENTE con un JSON válido que siga este esquema:
{json.dumps(schema, indent=2)}

No incluyas texto adicional, solo el JSON.
"""
        full_prompt = f"{prompt}\n\n{json_instruction}"

        response = await self.generate(
            prompt=full_prompt,
            system_prompt=system_prompt,
            temperature=temperature,
            **kwargs,
        )

        # Try to parse JSON from response
        return self._extract_json(response.content)

    def _extract_json(self, content: str) -> dict[str, Any]:
        """
        Extract and parse JSON from LLM response, handling common formatting issues.

        Args:
            content: Raw response content from LLM

        Returns:
            Parsed JSON object

        Raises:
            ValueError: If JSON cannot be extracted or parsed
        """
        original_content = content
        content = content.strip()

        # Strategy 1: Try direct parse (cleanest case)
        try:
            return json.loads(content)
        except json.JSONDecodeError:
            pass

        # Strategy 2: Remove markdown code blocks
        # Handle ```json ... ``` or ``` ... ```
        code_block_pattern = r"```(?:json)?\s*([\s\S]*?)\s*```"
        matches = re.findall(code_block_pattern, content)
        if matches:
            for match in matches:
                try:
                    return json.loads(match.strip())
                except json.JSONDecodeError:
                    continue

        # Strategy 3: Find JSON object/array boundaries
        # Look for outermost { } or [ ]
        json_patterns = [
            (r"\{[\s\S]*\}", "object"),  # JSON object
            (r"\[[\s\S]*\]", "array"),   # JSON array
        ]

        for pattern, json_type in json_patterns:
            matches = re.findall(pattern, content)
            if matches:
                # Try the longest match first (most likely to be complete)
                for match in sorted(matches, key=len, reverse=True):
                    try:
                        return json.loads(match)
                    except json.JSONDecodeError:
                        continue

        # Strategy 4: Clean common issues and retry
        cleaned = content
        # Remove leading/trailing non-JSON text
        if "{" in cleaned:
            start = cleaned.find("{")
            end = cleaned.rfind("}") + 1
            if start < end:
                cleaned = cleaned[start:end]
                try:
                    return json.loads(cleaned)
                except json.JSONDecodeError:
                    pass

        if "[" in cleaned:
            start = cleaned.find("[")
            end = cleaned.rfind("]") + 1
            if start < end:
                cleaned = cleaned[start:end]
                try:
                    return json.loads(cleaned)
                except json.JSONDecodeError:
                    pass

        # All strategies failed
        logger.error(f"Failed to parse Gemini response as JSON")
        logger.debug(f"Response content: {original_content[:500]}...")
        raise ValueError(
            f"Failed to extract valid JSON from response. "
            f"Content preview: {original_content[:200]}..."
        )
