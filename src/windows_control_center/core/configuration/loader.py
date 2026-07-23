"""Configuration loader with validation and corruption recovery.

Recovery policy:
- Missing config file  → return default AppConfig (no error).
- Unreadable file      → log warning, return default AppConfig.
- Invalid JSON         → back up corrupt file, return default AppConfig.
- Pydantic validation  → back up corrupt file, return default AppConfig.

A backup is written before any reset so the user's previous settings are not
silently discarded. The backup path is logged so it can be reported in the UI.
"""

from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

import structlog

from windows_control_center.core.configuration.schema import AppConfig
from windows_control_center.core.errors.base import ConfigurationError

_CONFIG_FILENAME = "config.json"
_BACKUP_FILENAME = "config.corrupt.backup.json"

log = structlog.get_logger(__name__)


class ConfigLoader:
    """Loads, validates, and saves application configuration."""

    def __init__(self, config_dir: Path | None = None) -> None:
        self._config_dir = config_dir or _default_config_dir()
        self._config_path = self._config_dir / _CONFIG_FILENAME
        self._backup_path = self._config_dir / _BACKUP_FILENAME

    @property
    def config_path(self) -> Path:
        """Return the path to the active configuration file."""
        return self._config_path

    @property
    def backup_path(self) -> Path:
        """Return the path where a corrupt configuration would be backed up."""
        return self._backup_path

    def load(self) -> AppConfig:
        """Load configuration from disk, recovering from corruption if necessary.

        Always returns a valid AppConfig. Never raises on corrupt input.
        """
        self._config_dir.mkdir(parents=True, exist_ok=True)

        if not self._config_path.exists():
            log.info("config_not_found_using_defaults", path=str(self._config_path))
            return AppConfig()

        try:
            raw = self._config_path.read_text(encoding="utf-8")
        except OSError as exc:
            log.warning("config_read_error", path=str(self._config_path), error=str(exc))
            return AppConfig()

        try:
            data = json.loads(raw)
        except json.JSONDecodeError as exc:
            log.warning("config_invalid_json", path=str(self._config_path), error=str(exc))
            self._backup_corrupt()
            return AppConfig()

        try:
            config = AppConfig.model_validate(data)
        except Exception as exc:
            log.warning("config_validation_failed", path=str(self._config_path), error=str(exc))
            self._backup_corrupt()
            return AppConfig()

        log.info("config_loaded", path=str(self._config_path), schema_version=config.schema_version)
        return config

    def save(self, config: AppConfig) -> None:
        """Persist the configuration to disk.

        Raises ConfigurationError if the file cannot be written.
        """
        self._config_dir.mkdir(parents=True, exist_ok=True)
        try:
            data = config.model_dump()
            self._config_path.write_text(
                json.dumps(data, indent=2, ensure_ascii=False),
                encoding="utf-8",
            )
            log.info("config_saved", path=str(self._config_path))
        except OSError as exc:
            raise ConfigurationError(
                title="Configuration Save Failed",
                explanation=f"Could not write configuration to {self._config_path}.",
                suggested_action=(
                    "Check that the application data directory is writable "
                    "and that the disk has available space."
                ),
                technical_details=str(exc),
            ) from exc

    def _backup_corrupt(self) -> None:
        """Copy the corrupt config to the backup path before resetting to defaults."""
        if not self._config_path.exists():
            return
        try:
            shutil.copy2(self._config_path, self._backup_path)
            log.info(
                "corrupt_config_backed_up",
                original=str(self._config_path),
                backup=str(self._backup_path),
            )
        except OSError as exc:
            log.warning("config_backup_failed", error=str(exc))


def _default_config_dir() -> Path:
    """Return the platform-appropriate configuration directory."""
    if sys.platform == "win32":
        import os

        app_data = os.environ.get("APPDATA", "")
        if app_data:
            return Path(app_data) / "WindowsControlCenter"
    # Non-Windows fallback: development and CI environments.
    return Path.home() / ".windows_control_center"
