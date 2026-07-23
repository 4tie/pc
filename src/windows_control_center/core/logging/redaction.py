"""Structlog processor for redacting sensitive field values from log records.

Sensitive field names are matched case-insensitively. Nested structures are
not inspected to keep hot-path overhead minimal.

Secrets, tokens, passwords, and API keys must never appear in log output.
"""

from __future__ import annotations

from typing import Any

# Field names whose values must always be redacted.
_SENSITIVE_KEYS: frozenset[str] = frozenset(
    {
        "password",
        "passwd",
        "token",
        "secret",
        "api_key",
        "apikey",
        "key",
        "credential",
        "credentials",
        "auth",
        "authorization",
        "private_key",
        "access_token",
        "refresh_token",
        "session",
        "cookie",
        "bearer",
        "signature",
    }
)

_REDACTED = "[REDACTED]"


def redact_sensitive_fields(
    logger: Any,
    method_name: str,
    event_dict: dict[str, Any],
) -> dict[str, Any]:
    """Structlog processor that replaces sensitive field values with [REDACTED].

    Compatible with the structlog processor chain signature:
        (logger, method_name, event_dict) -> event_dict
    """
    for key in list(event_dict.keys()):
        if key.lower() in _SENSITIVE_KEYS:
            event_dict[key] = _REDACTED
    return event_dict
