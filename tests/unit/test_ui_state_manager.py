"""Unit tests for UiStateManager."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from windows_control_center.app.ui_state import UiStateManager


@pytest.mark.unit
class TestUiStateManagerLoad:
    def test_load_returns_defaults_when_file_absent(self, tmp_path: Path) -> None:
        mgr = UiStateManager(config_dir=tmp_path)
        state = mgr.load()
        assert state.active_module_id == "home"
        assert state.sidebar_collapsed is False
        assert state.window_geometry_b64 is None
        assert state.window_state_b64 is None

    def test_load_reads_persisted_values(self, tmp_path: Path) -> None:
        mgr = UiStateManager(config_dir=tmp_path)
        mgr.save(
            active_module_id="services",
            sidebar_collapsed=True,
        )
        state = mgr.load()
        assert state.active_module_id == "services"
        assert state.sidebar_collapsed is True

    def test_load_recovers_from_corrupt_json(self, tmp_path: Path) -> None:
        state_file = tmp_path / "ui_state.json"
        state_file.write_text("NOT VALID JSON {{{{", encoding="utf-8")
        mgr = UiStateManager(config_dir=tmp_path)
        state = mgr.load()
        assert state.active_module_id == "home"  # defaults

    def test_load_recovers_from_invalid_schema(self, tmp_path: Path) -> None:
        state_file = tmp_path / "ui_state.json"
        state_file.write_text(
            json.dumps({"active_module_id": 12345, "sidebar_collapsed": "WRONG_TYPE"}),
            encoding="utf-8",
        )
        mgr = UiStateManager(config_dir=tmp_path)
        state = mgr.load()
        # Pydantic may coerce or fail; either way we get a valid object back.
        assert isinstance(state.sidebar_collapsed, bool)


@pytest.mark.unit
class TestUiStateManagerSave:
    def test_save_creates_file(self, tmp_path: Path) -> None:
        mgr = UiStateManager(config_dir=tmp_path)
        mgr.save(active_module_id="network", sidebar_collapsed=False)
        assert (tmp_path / "ui_state.json").exists()

    def test_save_round_trips_geometry(self, tmp_path: Path) -> None:
        mgr = UiStateManager(config_dir=tmp_path)
        original = b"\x00\x01\x02\x03\xff"
        mgr.save(
            active_module_id="home",
            sidebar_collapsed=False,
            window_geometry=original,
        )
        state = mgr.load()
        decoded = mgr.decode_geometry(state)
        assert decoded == original

    def test_save_round_trips_window_state(self, tmp_path: Path) -> None:
        mgr = UiStateManager(config_dir=tmp_path)
        original = b"\xde\xad\xbe\xef"
        mgr.save(
            active_module_id="home",
            sidebar_collapsed=False,
            window_state=original,
        )
        state = mgr.load()
        decoded = mgr.decode_state(state)
        assert decoded == original

    def test_save_none_geometry_encodes_as_none(self, tmp_path: Path) -> None:
        mgr = UiStateManager(config_dir=tmp_path)
        mgr.save(active_module_id="home", sidebar_collapsed=False, window_geometry=None)
        state = mgr.load()
        assert mgr.decode_geometry(state) is None

    def test_decode_invalid_base64_returns_none(self, tmp_path: Path) -> None:
        mgr = UiStateManager(config_dir=tmp_path)
        state_file = tmp_path / "ui_state.json"
        state_file.write_text(
            json.dumps(
                {"active_module_id": "home", "window_geometry_b64": "!!!NOT-BASE64!!!"}
            ),
            encoding="utf-8",
        )
        state = mgr.load()
        assert mgr.decode_geometry(state) is None
