"""Persistent UI state management.

``UiStateManager`` reads and writes a ``ui_state.json`` file alongside
``config.json``.  The persisted data covers window geometry and the last
active module — state that should survive application restarts but is
separate from user-configured preferences (``AppConfig``).

The file is validated with Pydantic on load.  A corrupt or missing file
silently resets to defaults, matching the ``ConfigLoader`` recovery pattern.
"""

from __future__ import annotations

import base64
import json
from pathlib import Path
from typing import Any

import structlog
from pydantic import BaseModel, ConfigDict, ValidationError

_log: Any = structlog.get_logger(__name__)

_UI_STATE_FILENAME = "ui_state.json"


class _UiStateSchema(BaseModel):
    """Persisted UI state schema — validated on load."""

    model_config = ConfigDict(frozen=False)

    active_module_id: str = "home"
    sidebar_collapsed: bool = False
    window_geometry_b64: str | None = None
    window_state_b64: str | None = None


class UiStateManager:
    """Manages persistence of window geometry and UI navigation state.

    Usage::

        manager = UiStateManager(config_dir=Path("~/.wcc").expanduser())
        state = manager.load()
        # ... application runs ...
        manager.save(
            active_module_id="services",
            sidebar_collapsed=False,
            window_geometry=main_window.saveGeometry().data(),
            window_state=main_window.saveState().data(),
        )
    """

    def __init__(self, config_dir: Path | None = None) -> None:
        if config_dir is None:
            config_dir = Path.home() / ".windows_control_center"
        self._config_dir = config_dir
        self._state_file = config_dir / _UI_STATE_FILENAME

    # ------------------------------------------------------------------
    # Public interface
    # ------------------------------------------------------------------

    def load(self) -> _UiStateSchema:
        """Load and return the persisted UI state.

        Returns defaults if the file is absent, unreadable, or corrupt.
        """
        if not self._state_file.exists():
            _log.debug("ui_state_file_not_found", path=str(self._state_file))
            return _UiStateSchema()

        try:
            raw = self._state_file.read_text(encoding="utf-8")
            data = json.loads(raw)
            return _UiStateSchema.model_validate(data)
        except (OSError, json.JSONDecodeError, ValidationError) as exc:
            _log.warning(
                "ui_state_load_failed_using_defaults",
                path=str(self._state_file),
                error=str(exc),
            )
            return _UiStateSchema()

    def save(
        self,
        active_module_id: str,
        sidebar_collapsed: bool,
        window_geometry: bytes | None = None,
        window_state: bytes | None = None,
    ) -> None:
        """Persist the current UI state to disk.

        Failures are logged but not raised so that a failed save never
        crashes the application during shutdown.
        """
        schema = _UiStateSchema(
            active_module_id=active_module_id,
            sidebar_collapsed=sidebar_collapsed,
            window_geometry_b64=(
                base64.b64encode(window_geometry).decode() if window_geometry else None
            ),
            window_state_b64=(
                base64.b64encode(window_state).decode() if window_state else None
            ),
        )
        try:
            self._config_dir.mkdir(parents=True, exist_ok=True)
            self._state_file.write_text(
                schema.model_dump_json(indent=2), encoding="utf-8"
            )
            _log.debug("ui_state_saved", path=str(self._state_file))
        except OSError as exc:
            _log.error(
                "ui_state_save_failed",
                path=str(self._state_file),
                error=str(exc),
            )

    def decode_geometry(self, schema: _UiStateSchema) -> bytes | None:
        """Return window geometry bytes from the schema, or None."""
        if schema.window_geometry_b64 is None:
            return None
        try:
            return base64.b64decode(schema.window_geometry_b64)
        except Exception as exc:  # noqa: BLE001
            _log.warning("ui_state_geometry_decode_failed", error=str(exc))
            return None

    def decode_state(self, schema: _UiStateSchema) -> bytes | None:
        """Return window state bytes from the schema, or None."""
        if schema.window_state_b64 is None:
            return None
        try:
            return base64.b64decode(schema.window_state_b64)
        except Exception as exc:  # noqa: BLE001
            _log.warning("ui_state_window_state_decode_failed", error=str(exc))
            return None
