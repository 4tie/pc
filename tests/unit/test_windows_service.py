"""Unit tests for Windows service manager."""

from __future__ import annotations

from unittest.mock import MagicMock, patch

import pytest

from windows_control_center.core.commands.executor import CommandExecutor
from windows_control_center.core.services.windows_service import WindowsServiceManager
from windows_control_center.core.operations.model import OperationStatus
from windows_control_center.domain.models.system import CommandResult


@pytest.mark.unit
class TestWindowsServiceManager:
    @patch.object(CommandExecutor, "run")
    def test_list_services(self, mock_run: MagicMock) -> None:
        mock_run.return_value = CommandResult(
            exit_code=0,
            stdout=(
                "SERVICE_NAME: Spooler\n"
                "DISPLAY_NAME: Print Spooler\n"
                "STATE: 4 RUNNING\n"
                "START_TYPE: 2 AUTO_START\n"
                "PID: 100\n"
            ),
            stderr="",
            duration_ms=50,
        )

        mgr = WindowsServiceManager(executor=CommandExecutor())
        result = mgr.list_services()

        assert len(result) == 1
        assert result[0].name == "Spooler"
        assert result[0].status == "4 RUNNING"

    @patch.object(CommandExecutor, "run")
    def test_list_services_error(self, mock_run: MagicMock) -> None:
        mock_run.return_value = CommandResult(
            exit_code=1, stdout="", stderr="error", duration_ms=10
        )

        mgr = WindowsServiceManager(executor=CommandExecutor())
        with pytest.raises(Exception):
            mgr.list_services()

    @patch.object(CommandExecutor, "run")
    def test_start_service(self, mock_run: MagicMock) -> None:
        mock_run.return_value = CommandResult(
            exit_code=0, stdout="", stderr="", duration_ms=100
        )

        mgr = WindowsServiceManager(executor=CommandExecutor())
        result = mgr.start_service("Spooler")

        assert result.status == OperationStatus.SUCCEEDED
        assert "Spooler" in result.message

    @patch.object(CommandExecutor, "run")
    def test_start_service_failure(self, mock_run: MagicMock) -> None:
        mock_run.return_value = CommandResult(
            exit_code=1, stdout="", stderr="access denied", duration_ms=10
        )

        mgr = WindowsServiceManager(executor=CommandExecutor())
        result = mgr.start_service("Spooler")

        assert result.status == OperationStatus.FAILED

    @patch.object(CommandExecutor, "run")
    def test_stop_service(self, mock_run: MagicMock) -> None:
        mock_run.return_value = CommandResult(
            exit_code=0, stdout="", stderr="", duration_ms=100
        )

        mgr = WindowsServiceManager(executor=CommandExecutor())
        result = mgr.stop_service("Spooler")

        assert result.status == OperationStatus.SUCCEEDED

    @patch.object(CommandExecutor, "run")
    def test_parse_multiple_services(self, mock_run: MagicMock) -> None:
        mock_run.return_value = CommandResult(
            exit_code=0,
            stdout=(
                "SERVICE_NAME: A\n"
                "DISPLAY_NAME: Service A\n"
                "STATE: 4 RUNNING\n"
                "\n"
                "SERVICE_NAME: B\n"
                "DISPLAY_NAME: Service B\n"
                "STATE: 1 STOPPED\n"
            ),
            stderr="",
            duration_ms=10,
        )

        mgr = WindowsServiceManager(executor=CommandExecutor())
        result = mgr.list_services()

        assert len(result) == 2
        assert result[0].name == "A"
        assert result[1].name == "B"
