"""Application logging configuration using structlog.

Sets up:
- A rotating file log for general application events.
- A separate audit log for system-changing operations.
- Console output when running in development mode.

Log files are written to the Windows AppData directory on production Windows
systems and to ~/.windows_control_center/logs on other platforms (development/CI).

Secrets and sensitive values are stripped by the redaction processor before
any record is written.
"""

from __future__ import annotations

import logging
import logging.handlers
import sys
from pathlib import Path
from typing import Any

import structlog

from windows_control_center.core.logging.redaction import redact_sensitive_fields


def _get_log_directory(override: Path | None = None) -> Path:
    """Return the platform-appropriate log directory."""
    if override is not None:
        return override

    if sys.platform == "win32":
        import os

        app_data = os.environ.get("APPDATA", "")
        if app_data:
            return Path(app_data) / "WindowsControlCenter" / "logs"

    # Non-Windows fallback: used during development and CI.
    return Path.home() / ".windows_control_center" / "logs"


def configure_logging(
    level: str = "INFO",
    development_mode: bool = False,
    max_bytes: int = 10 * 1024 * 1024,
    backup_count: int = 5,
    log_dir_override: Path | None = None,
) -> Path:
    """Configure structured application logging.

    Returns the log directory path so callers can report it on startup errors.

    Parameters
    ----------
    level:
        Logging level name (DEBUG, INFO, WARNING, ERROR, CRITICAL).
    development_mode:
        When True, also writes human-readable output to stdout.
    max_bytes:
        Maximum size of each rotating log file in bytes.
    backup_count:
        Number of backup log files to retain.
    log_dir_override:
        Override the default log directory (useful in tests).
    """
    log_dir = _get_log_directory(log_dir_override)
    log_dir.mkdir(parents=True, exist_ok=True)

    numeric_level = getattr(logging, level.upper(), logging.INFO)

    # ------------------------------------------------------------------ #
    # stdlib root logger                                                   #
    # ------------------------------------------------------------------ #
    root = logging.getLogger()
    root.setLevel(numeric_level)
    root.handlers.clear()

    formatter = logging.Formatter("%(message)s")

    # Rotating application log
    app_log = log_dir / "windows_control_center.log"
    file_handler = logging.handlers.RotatingFileHandler(
        app_log,
        maxBytes=max_bytes,
        backupCount=backup_count,
        encoding="utf-8",
    )
    file_handler.setLevel(numeric_level)
    file_handler.setFormatter(formatter)
    root.addHandler(file_handler)

    # Audit log: append-only record of state-changing operations.
    audit_log = log_dir / "audit.log"
    audit_handler = logging.handlers.RotatingFileHandler(
        audit_log,
        maxBytes=max_bytes,
        backupCount=backup_count,
        encoding="utf-8",
    )
    audit_handler.setLevel(logging.INFO)
    audit_handler.setFormatter(formatter)
    audit_logger = logging.getLogger("audit")
    audit_logger.handlers.clear()
    audit_logger.addHandler(audit_handler)
    audit_logger.propagate = False

    # Console output in development mode
    if development_mode:
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(numeric_level)
        console_handler.setFormatter(formatter)
        root.addHandler(console_handler)

    # ------------------------------------------------------------------ #
    # structlog processor chain                                            #
    # ------------------------------------------------------------------ #
    shared_processors: list[Any] = [
        structlog.contextvars.merge_contextvars,
        structlog.stdlib.add_log_level,
        structlog.stdlib.add_logger_name,
        structlog.processors.TimeStamper(fmt="iso"),
        redact_sensitive_fields,
        structlog.processors.StackInfoRenderer(),
        structlog.processors.ExceptionRenderer(),
    ]

    renderer: Any
    if development_mode:
        renderer = structlog.dev.ConsoleRenderer(colors=False)
    else:
        renderer = structlog.processors.JSONRenderer()

    structlog.configure(
        processors=[*shared_processors, renderer],
        wrapper_class=structlog.make_filtering_bound_logger(numeric_level),
        context_class=dict,
        logger_factory=structlog.stdlib.LoggerFactory(),
        cache_logger_on_first_use=True,
    )

    return log_dir
