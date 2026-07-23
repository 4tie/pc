"""Unit tests for Windows Update service."""

from __future__ import annotations

from unittest.mock import MagicMock

import pytest

from windows_control_center.core.services.windows_update_service import WindowsUpdateService
from windows_control_center.domain.models.system import CommandResult


@pytest.mark.unit
class TestWindowsUpdateService:
    def _make_result(self, stdout: str = "", exit_code: int = 0) -> CommandResult:
        return CommandResult(exit_code=exit_code, stdout=stdout, stderr="", duration_ms=100)

    def _make_svc(self, result: CommandResult) -> WindowsUpdateService:
        executor = MagicMock()
        executor.run.return_value = result
        return WindowsUpdateService(executor=executor)

    def test_list_updates(self) -> None:
        svc = self._make_svc(self._make_result(
            stdout='[{"HotFixID":"KB5001234","Description":"Update",'
            '"InstalledOn":"2024-01-01"}]'
        ))
        result = svc.list_updates()
        assert len(result) == 1
        assert result[0].kb_article == "KB5001234"

    def test_list_updates_empty(self) -> None:
        svc = self._make_svc(self._make_result(stdout="[]"))
        result = svc.list_updates()
        assert len(result) == 0

    def test_list_updates_invalid_json(self) -> None:
        svc = self._make_svc(self._make_result(stdout="not json"))
        result = svc.list_updates()
        assert len(result) == 0

    def test_install_update_success(self) -> None:
        svc = self._make_svc(self._make_result(exit_code=0))
        result = svc.install_update("KB5001234")
        assert result.succeeded

    def test_install_update_failure(self) -> None:
        svc = self._make_svc(self._make_result(exit_code=1))
        result = svc.install_update("KB9999999")
        assert result.failed

    def test_parse_hotfix_output_single(self) -> None:
        stdout = '{"HotFixID":"KB123","Description":"Update","InstalledOn":"2024-01-01"}'
        result = WindowsUpdateService._parse_hotfix_output(stdout)
        assert len(result) == 1
        assert result[0].kb_article == "KB123"

    def test_parse_hotfix_output_array(self) -> None:
        stdout = '[{"HotFixID":"KB1","Description":"A"},{"HotFixID":"KB2","Description":"B"}]'
        result = WindowsUpdateService._parse_hotfix_output(stdout)
        assert len(result) == 2
