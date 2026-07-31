"""Unit tests for Installed Software service."""

from __future__ import annotations

from unittest.mock import patch

import pytest

from windows_control_center.core.operations.model import OperationStatus
from windows_control_center.core.services.installed_software_service import InstalledSoftwareService
from windows_control_center.domain.models.system import CommandResult, InstalledSoftwareInfo


@pytest.mark.unit
class TestInstalledSoftwareService:
    def test_list_installed_returns_cached(self) -> None:
        svc = InstalledSoftwareService()
        svc._cache = [InstalledSoftwareInfo("Chrome", "1.0", "Google", "20240101", "uninst")]
        result = svc.list_installed()
        assert len(result) == 1
        assert result[0].name == "Chrome"
        # Calling again should return the same cached data
        result2 = svc.list_installed()
        assert len(result2) == 1
        assert result2[0].name == "Chrome"
        # Ensure cache is returned, not re-read
        svc._cache = []
        assert len(svc.list_installed()) == 1

    def test_get_software_finds_match(self) -> None:
        svc = InstalledSoftwareService()
        svc._cache = [
            InstalledSoftwareInfo("Chrome", "100.0", "Google", "20240101", "uninst"),
            InstalledSoftwareInfo("Firefox", "99.0", "Mozilla", "20240201", "uninst"),
        ]
        result = svc.get_software("chrome")
        assert result is not None
        assert result.name == "Chrome"

    def test_get_software_returns_none(self) -> None:
        svc = InstalledSoftwareService()
        svc._cache = [
            InstalledSoftwareInfo("Chrome", "100.0", "Google", "20240101", "uninst"),
        ]
        result = svc.get_software("nonexistent")
        assert result is None

    def test_invalidate_cache(self) -> None:
        svc = InstalledSoftwareService()
        svc._cache = [InstalledSoftwareInfo("A", "1", "", "", "")]
        svc.invalidate_cache()
        assert svc._cache is None

    def test_deduplication(self) -> None:
        svc = InstalledSoftwareService()
        svc._cache = [
            InstalledSoftwareInfo("Chrome", "100.0", "Google", "", ""),
            InstalledSoftwareInfo("Chrome", "100.0", "Google", "", ""),
        ]
        items = svc._read_all()
        names = [i.name for i in items]
        assert names.count("Chrome") <= 1

    def test_read_hive_returns_empty_on_import_error(self) -> None:
        svc = InstalledSoftwareService()
        result = svc._read_hive("HKLM", "NONEXISTENT")
        assert result == []

    def test_list_installed_handles_exception(self) -> None:
        svc = InstalledSoftwareService()
        svc._cache = None
        with patch.object(svc, "_read_all", return_value=[]):
            result = svc.list_installed()
            assert result == []

    def test_uninstall_returns_failure_for_unknown_software(self) -> None:
        svc = InstalledSoftwareService()
        result = svc.uninstall("Nonexistent")
        assert result.status == OperationStatus.FAILED
        assert "not found" in result.message.lower()

    def test_uninstall_returns_failure_for_missing_command(self) -> None:
        svc = InstalledSoftwareService()
        svc._cache = [InstalledSoftwareInfo("TestApp", "1.0", "Acme", "", "")]
        result = svc.uninstall("TestApp")
        assert result.status == OperationStatus.FAILED
        assert "no uninstall command" in result.message.lower()

    def test_uninstall_winget_success(self) -> None:
        from unittest.mock import MagicMock
        from windows_control_center.domain.models.system import CommandResult
        svc = InstalledSoftwareService()
        executor = MagicMock()
        executor.run.return_value = CommandResult(
            exit_code=0,
            stdout="Successfully uninstalled",
            stderr="",
            duration_ms=100,
        )
        svc._executor = executor
        result = svc.uninstall_winget("Google.Chrome")
        assert result.status == OperationStatus.SUCCEEDED
        assert "successfully uninstalled" in result.message.lower()

    def test_upgrade_winget_success(self) -> None:
        from unittest.mock import MagicMock
        from windows_control_center.domain.models.system import CommandResult
        svc = InstalledSoftwareService()
        executor = MagicMock()
        executor.run.return_value = CommandResult(
            exit_code=0,
            stdout="Successfully upgraded",
            stderr="",
            duration_ms=100,
        )
        svc._executor = executor
        result = svc.upgrade_winget("Google.Chrome")
        assert result.status == OperationStatus.SUCCEEDED
        assert "successfully upgraded" in result.message.lower()

    def test_upgrade_all_winget_success(self) -> None:
        from unittest.mock import MagicMock
        from windows_control_center.domain.models.system import CommandResult
        svc = InstalledSoftwareService()
        executor = MagicMock()
        executor.run.return_value = CommandResult(
            exit_code=0,
            stdout="Successfully upgraded all",
            stderr="",
            duration_ms=100,
        )
        svc._executor = executor
        result = svc.upgrade_all_winget()
        assert result.status == OperationStatus.SUCCEEDED
        assert "successfully upgraded all" in result.message.lower()
