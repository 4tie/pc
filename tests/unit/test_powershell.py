"""Unit tests for PowerShell service."""

from __future__ import annotations

from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

from windows_control_center.core.commands.executor import CommandExecutor
from windows_control_center.core.commands.powershell import PowerShellService
from windows_control_center.core.errors.base import PowerShellExecutionError
from windows_control_center.domain.models.system import CommandResult


@pytest.mark.unit
class TestPowerShellService:
    def test_missing_script_raises(self) -> None:
        svc = PowerShellService()
        with pytest.raises(PowerShellExecutionError, match="not found"):
            svc.run_script("/nonexistent/script.ps1")

    def test_wrong_extension_raises(self, tmp_path: Path) -> None:
        script = tmp_path / "test.py"
        script.write_text("echo hello")
        svc = PowerShellService()
        with pytest.raises(PowerShellExecutionError, match="not a PowerShell"):
            svc.run_script(script)

    def test_empty_command_raises(self) -> None:
        svc = PowerShellService()
        with pytest.raises(PowerShellExecutionError, match="Empty"):
            svc.run_command("")

    def test_whitespace_command_raises(self) -> None:
        svc = PowerShellService()
        with pytest.raises(PowerShellExecutionError, match="Empty"):
            svc.run_command("   ")

    @patch.object(CommandExecutor, "run")
    def test_run_script_calls_executor(self, mock_run: MagicMock, tmp_path: Path) -> None:
        mock_run.return_value = CommandResult(
            exit_code=0, stdout="ok", stderr="", duration_ms=10
        )
        script = tmp_path / "test.ps1"
        script.write_text("Write-Output hello")

        svc = PowerShellService(executor=CommandExecutor())
        result = svc.run_script(script)

        assert result.exit_code == 0
        mock_run.assert_called_once()
        args = mock_run.call_args[0][0]
        assert "powershell.exe" in args
        assert "-File" in args

    @patch.object(CommandExecutor, "run")
    def test_run_command_calls_executor(self, mock_run: MagicMock) -> None:
        mock_run.return_value = CommandResult(
            exit_code=0, stdout="result", stderr="", duration_ms=5
        )

        svc = PowerShellService(executor=CommandExecutor())
        result = svc.run_command("Get-Process")

        assert result.exit_code == 0
        args = mock_run.call_args[0][0]
        assert "-Command" in args

    @patch.object(CommandExecutor, "run")
    def test_run_script_with_args(self, mock_run: MagicMock, tmp_path: Path) -> None:
        mock_run.return_value = CommandResult(
            exit_code=0, stdout="", stderr="", duration_ms=5
        )
        script = tmp_path / "test.ps1"
        script.write_text("param($x)")

        svc = PowerShellService(executor=CommandExecutor())
        svc.run_script(script, args=["-x", "value"])

        args = mock_run.call_args[0][0]
        assert "-x" in args
        assert "value" in args
