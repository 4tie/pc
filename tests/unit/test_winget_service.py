"""Unit tests for Winget service."""

from __future__ import annotations

from unittest.mock import MagicMock

import pytest

from windows_control_center.core.services.winget_service import WingetService
from windows_control_center.domain.models.system import CommandResult


@pytest.mark.unit
class TestWingetService:
    def _make_result(self, stdout: str = "", exit_code: int = 0) -> CommandResult:
        return CommandResult(exit_code=exit_code, stdout=stdout, stderr="", duration_ms=100)

    def _make_svc(self, result: CommandResult) -> WingetService:
        executor = MagicMock()
        executor.run.return_value = result
        return WingetService(executor=executor)

    def test_list_installed(self) -> None:
        svc = self._make_svc(self._make_result(
            stdout="Name                 Id                    Version  Source\n"
                   "---                  ---                   -------  ------\n"
                   "Google Chrome        Google.Chrome         100.0    winget\n"
        ))
        result = svc.list_installed()
        assert len(result) >= 1

    def test_search(self) -> None:
        svc = self._make_svc(self._make_result(
            stdout="Name                 Id                    Version  Source\n"
                   "---                  ---                   -------  ------\n"
                   "Mozilla Firefox      Mozilla.Firefox       99.0     winget\n"
        ))
        result = svc.search("firefox")
        assert len(result) >= 1

    def test_install_success(self) -> None:
        svc = self._make_svc(self._make_result(exit_code=0))
        result = svc.install("Google.Chrome")
        assert result.succeeded

    def test_install_failure(self) -> None:
        svc = self._make_svc(self._make_result(exit_code=1))
        result = svc.install("Nonexistent")
        assert result.failed

    def test_uninstall_success(self) -> None:
        svc = self._make_svc(self._make_result(exit_code=0))
        result = svc.uninstall("Google.Chrome")
        assert result.succeeded

    def test_upgrade_success(self) -> None:
        svc = self._make_svc(self._make_result(exit_code=0))
        result = svc.upgrade("Google.Chrome")
        assert result.succeeded

    def test_parse_list_output(self) -> None:
        stdout = (
            "Name                 Id                    Version  Source\n"
            "---                  ---                   -------  ------\n"
            "Google Chrome        Google.Chrome         100.0    winget\n"
            "Mozilla Firefox      Mozilla.Firefox       99.0     winget\n"
        )
        result = WingetService._parse_list_output(stdout)
        assert len(result) == 2
