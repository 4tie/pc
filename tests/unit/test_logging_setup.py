"""Unit tests for logging configuration and the redaction processor."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest
import structlog

from windows_control_center.core.logging.redaction import (
    _REDACTED,
    _SENSITIVE_KEYS,
    redact_sensitive_fields,
)
from windows_control_center.core.logging.setup import configure_logging


@pytest.mark.unit
class TestRedactionProcessor:
    def _call(self, event_dict: dict[str, Any]) -> dict[str, Any]:
        return redact_sensitive_fields(None, "info", event_dict)

    def test_redacts_password(self) -> None:
        result = self._call({"event": "login", "password": "hunter2"})
        assert result["password"] == _REDACTED

    def test_redacts_token(self) -> None:
        result = self._call({"event": "auth", "token": "abc123"})
        assert result["token"] == _REDACTED

    def test_redacts_api_key(self) -> None:
        result = self._call({"event": "call", "api_key": "secret"})
        assert result["api_key"] == _REDACTED

    def test_redacts_secret(self) -> None:
        result = self._call({"event": "x", "secret": "shh"})
        assert result["secret"] == _REDACTED

    def test_redacts_key(self) -> None:
        result = self._call({"event": "x", "key": "value"})
        assert result["key"] == _REDACTED

    def test_does_not_redact_safe_fields(self) -> None:
        result = self._call({"event": "login", "username": "alice", "level": "INFO"})
        assert result["username"] == "alice"
        assert result["level"] == "INFO"

    def test_preserves_event(self) -> None:
        result = self._call({"event": "something_happened"})
        assert result["event"] == "something_happened"

    def test_case_insensitive_matching(self) -> None:
        result = self._call({"PASSWORD": "hunter2"})
        assert result["PASSWORD"] == _REDACTED

    def test_returns_same_dict(self) -> None:
        d: dict[str, Any] = {"event": "x"}
        result = self._call(d)
        assert result is d

    def test_all_defined_keys_are_redacted(self) -> None:
        for key in _SENSITIVE_KEYS:
            result = self._call({"event": "x", key: "secret_value"})
            assert result[key] == _REDACTED, f"Expected {key!r} to be redacted"

    def test_empty_dict_is_returned_unchanged(self) -> None:
        result = self._call({})
        assert result == {}

    def test_non_sensitive_dict_is_returned_unchanged(self) -> None:
        d: dict[str, Any] = {"event": "boot", "pid": 1234, "status": "ok"}
        result = self._call(d)
        assert result == d


@pytest.mark.unit
class TestConfigureLogging:
    def test_returns_log_dir_path(self, tmp_log_dir: Path) -> None:
        result = configure_logging(
            level="DEBUG",
            development_mode=True,
            log_dir_override=tmp_log_dir,
        )
        assert isinstance(result, Path)
        assert result == tmp_log_dir

    def test_creates_log_directory(self, tmp_path: Path) -> None:
        log_dir = tmp_path / "nested" / "logs"
        configure_logging(log_dir_override=log_dir)
        assert log_dir.exists()

    def test_creates_app_log_file(self, tmp_log_dir: Path) -> None:
        configure_logging(log_dir_override=tmp_log_dir)
        assert (tmp_log_dir / "windows_control_center.log").exists()

    def test_creates_audit_log_file(self, tmp_log_dir: Path) -> None:
        configure_logging(log_dir_override=tmp_log_dir)
        assert (tmp_log_dir / "audit.log").exists()

    def test_does_not_raise_on_debug_level(self, tmp_log_dir: Path) -> None:
        configure_logging(level="DEBUG", log_dir_override=tmp_log_dir)

    def test_does_not_raise_on_warning_level(self, tmp_log_dir: Path) -> None:
        configure_logging(level="WARNING", log_dir_override=tmp_log_dir)

    def test_structlog_is_usable_after_configure(self, tmp_log_dir: Path) -> None:
        configure_logging(level="INFO", log_dir_override=tmp_log_dir)
        log = structlog.get_logger("test")
        # Should not raise
        log.info("test_event", key="value")
