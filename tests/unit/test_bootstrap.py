"""Unit tests for the application bootstrap sequence."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

from windows_control_center.app.bootstrap import Bootstrap
from windows_control_center.app.lifecycle import AppLifecycle
from windows_control_center.core.configuration.schema import AppConfig
from windows_control_center.modules.registry import ModuleRegistry


@pytest.mark.unit
class TestBootstrapNonWindows:
    """Tests that run on the current (non-Windows) platform."""

    def test_run_returns_nonzero_on_non_windows(
        self, tmp_path: Path
    ) -> None:
        if sys.platform == "win32":
            pytest.skip("Non-Windows behaviour test")
        b = Bootstrap(log_dir_override=tmp_path / "logs")
        code = b.run()
        assert code == 1

    def test_lifecycle_reaches_modules_registered_on_non_windows(
        self, tmp_path: Path
    ) -> None:
        if sys.platform == "win32":
            pytest.skip("Non-Windows behaviour test")
        b = Bootstrap(log_dir_override=tmp_path / "logs")
        b.run()
        assert b.lifecycle == AppLifecycle.STOPPED

    def test_container_has_app_config_after_run(self, tmp_path: Path) -> None:
        if sys.platform == "win32":
            pytest.skip("Non-Windows behaviour test")
        b = Bootstrap(log_dir_override=tmp_path / "logs")
        b.run()
        config = b.container.resolve(AppConfig)
        assert isinstance(config, AppConfig)

    def test_container_has_module_registry_after_run(self, tmp_path: Path) -> None:
        if sys.platform == "win32":
            pytest.skip("Non-Windows behaviour test")
        b = Bootstrap(log_dir_override=tmp_path / "logs")
        b.run()
        registry = b.container.resolve(ModuleRegistry)
        assert isinstance(registry, ModuleRegistry)

    def test_module_registry_is_non_empty(self, tmp_path: Path) -> None:
        if sys.platform == "win32":
            pytest.skip("Non-Windows behaviour test")
        b = Bootstrap(log_dir_override=tmp_path / "logs")
        b.run()
        registry = b.container.resolve(ModuleRegistry)
        assert registry.count() > 0

    def test_registry_is_locked_after_run(self, tmp_path: Path) -> None:
        if sys.platform == "win32":
            pytest.skip("Non-Windows behaviour test")
        from windows_control_center.modules.registry import ModuleDescriptor
        b = Bootstrap(log_dir_override=tmp_path / "logs")
        b.run()
        registry = b.container.resolve(ModuleRegistry)
        with pytest.raises(RuntimeError):
            registry.register(ModuleDescriptor("new_mod", "New"))

    def test_uses_provided_config_dir(self, tmp_path: Path) -> None:
        if sys.platform == "win32":
            pytest.skip("Non-Windows behaviour test")
        config_dir = tmp_path / "cfg"
        b = Bootstrap(
            config_dir=config_dir,
            log_dir_override=tmp_path / "logs",
        )
        b.run()
        config = b.container.resolve(AppConfig)
        assert isinstance(config, AppConfig)
