"""LLM Client Factory."""

import logging

from app.config import settings
from app.infrastructure.external.llm.base import BaseLLMClient
from app.infrastructure.external.llm.openai_client import OpenAIClient
from app.infrastructure.external.llm.anthropic_client import AnthropicClient
from app.infrastructure.external.llm.gemini_client import GeminiClient

logger = logging.getLogger(__name__)


def get_llm_client(
    provider: str | None = None,
    model: str | None = None,
    api_key: str | None = None,
) -> BaseLLMClient:
    """
    Factory function to get an LLM client.

    Args:
        provider: LLM provider ("openai", "anthropic", or "gemini")
                  If None, uses settings.default_llm_provider
        model: Model name to use
               If None, uses the provider's configured default
        api_key: API key to use (overrides server configuration)
                 If None, uses the API key from settings

    Returns:
        Configured LLM client instance

    Raises:
        ValueError: If provider is not supported or API key is missing
    """
    provider = provider or settings.default_llm_provider

    if provider == "openai":
        effective_api_key = api_key or settings.openai_api_key
        if not effective_api_key:
            raise ValueError("OpenAI API key not configured. Please provide an API key.")

        model = model or settings.openai_model
        logger.info(f"Creating OpenAI client with model: {model} (custom_key: {bool(api_key)})")
        return OpenAIClient(
            api_key=effective_api_key,
            model=model,
        )

    elif provider == "anthropic":
        effective_api_key = api_key or settings.anthropic_api_key
        if not effective_api_key:
            raise ValueError("Anthropic API key not configured. Please provide an API key.")

        model = model or settings.anthropic_model
        logger.info(f"Creating Anthropic client with model: {model} (custom_key: {bool(api_key)})")
        return AnthropicClient(
            api_key=effective_api_key,
            model=model,
        )

    elif provider == "gemini":
        effective_api_key = api_key or settings.gemini_api_key
        if not effective_api_key:
            raise ValueError("Gemini API key not configured. Please provide an API key.")

        model = model or settings.gemini_model
        logger.info(f"Creating Gemini client with model: {model} (custom_key: {bool(api_key)})")
        return GeminiClient(
            api_key=effective_api_key,
            model=model,
        )

    else:
        raise ValueError(f"Unsupported LLM provider: {provider}")


async def test_llm_connection(provider: str | None = None) -> dict:
    """
    Test LLM connection with a simple prompt.

    Args:
        provider: LLM provider to test (or default)

    Returns:
        Dict with test results
    """
    try:
        client = get_llm_client(provider)
        response = await client.generate(
            prompt="Say 'Hello' in one word.",
            max_tokens=10,
            temperature=0,
        )

        return {
            "status": "success",
            "provider": client.provider,
            "model": client.model,
            "response": response.content[:100],
            "tokens_used": response.total_tokens,
        }
    except Exception as e:
        logger.error(f"LLM connection test failed: {e}")
        return {
            "status": "error",
            "provider": provider or settings.default_llm_provider,
            "error": str(e),
        }