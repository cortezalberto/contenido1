"""Secure HTTP utilities for Celery tasks.

This module provides a secure HTTP client wrapper that sanitizes
error messages to prevent API keys and tokens from being logged.
"""

import logging
import re
from typing import Any

import httpx

logger = logging.getLogger(__name__)


class SecureHTTPError(Exception):
    """HTTP error with sanitized message (no sensitive data)."""

    def __init__(self, message: str, status_code: int | None = None) -> None:
        self.message = message
        self.status_code = status_code
        super().__init__(message)


# Patterns that may contain sensitive data
SENSITIVE_PATTERNS = [
    (re.compile(r"(Authorization:\s*Bearer\s+)\S+", re.I), r"\1[REDACTED]"),
    (re.compile(r"(api[_-]?key[=:\s]+)\S+", re.I), r"\1[REDACTED]"),
    (re.compile(r"(token[=:\s]+)\S+", re.I), r"\1[REDACTED]"),
    (re.compile(r"(password[=:\s]+)\S+", re.I), r"\1[REDACTED]"),
    (re.compile(r"(secret[=:\s]+)\S+", re.I), r"\1[REDACTED]"),
]


def sanitize_error_message(message: str) -> str:
    """Remove sensitive data from error messages."""
    result = message
    for pattern, replacement in SENSITIVE_PATTERNS:
        result = pattern.sub(replacement, result)
    return result


def make_secure_request(
    method: str,
    url: str,
    headers: dict[str, str] | None = None,
    json: dict[str, Any] | None = None,
    timeout: float = 30.0,
) -> dict[str, Any]:
    """
    Make an HTTP request with secure error handling.

    This function wraps httpx to ensure that sensitive data
    (API keys, tokens) is never included in exception messages.

    Args:
        method: HTTP method (GET, POST, etc.)
        url: Target URL
        headers: Request headers (may contain Authorization)
        json: JSON body
        timeout: Request timeout in seconds

    Returns:
        Response JSON if successful

    Raises:
        SecureHTTPError: On any HTTP error (with sanitized message)
    """
    try:
        with httpx.Client(timeout=timeout) as client:
            response = client.request(
                method=method,
                url=url,
                headers=headers,
                json=json,
            )
            response.raise_for_status()
            return response.json()
    except httpx.HTTPStatusError as e:
        # Don't include request/response details that might contain headers
        safe_msg = f"HTTP {e.response.status_code} error for {url}"
        logger.error(safe_msg)
        raise SecureHTTPError(safe_msg, e.response.status_code) from None
    except httpx.TimeoutException:
        safe_msg = f"Request timeout for {url}"
        logger.error(safe_msg)
        raise SecureHTTPError(safe_msg) from None
    except httpx.RequestError as e:
        # Sanitize any sensitive data from the error message
        safe_msg = f"Request failed for {url}: {sanitize_error_message(str(e))}"
        logger.error(safe_msg)
        raise SecureHTTPError(safe_msg) from None


def post_to_n8n(
    webhook_url: str,
    payload: dict[str, Any],
    api_key: str,
    timeout: float = 30.0,
) -> dict[str, Any]:
    """
    Send a POST request to n8n webhook with secure error handling.

    Args:
        webhook_url: Full n8n webhook URL
        payload: Request payload (JSON)
        api_key: n8n API key for Authorization header
        timeout: Request timeout in seconds

    Returns:
        Response JSON if successful

    Raises:
        SecureHTTPError: On any HTTP error
    """
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }
    return make_secure_request(
        method="POST",
        url=webhook_url,
        headers=headers,
        json=payload,
        timeout=timeout,
    )