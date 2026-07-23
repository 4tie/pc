"""Unit tests for command executor."""

from __future__ import annotations

from subprocess import TimeoutExpired
from unittest.mock import MagicMock, patch

import pytest

from windows_control_center.core.commands.executor import CommandExecutor
from windows_control_center.core.errors.base import (
    CommandExecutionError,
)
from windows_control_center.domain.models.system import CommandResult


@pytest.mark.unit
class TestCommandExecutor:
    def test_empty_command_raises(self) -> None:
        executor = CommandExecutor()
        with pytest.raises(CommandExecutionError):
            executor.run([])

    @patch("windows_control_center.core.commands.executor.subprocess")
    def test_successful_command(self, mock_sub: MagicMock) -> None:
        mock_proc = MagicMock()
        mock_proc.returncode = 0
        mock_proc.stdout = "output"
        mock_proc.stderr = ""
        mock_sub.run.return_value = mock_proc

        executor = CommandExecutor()
        result = executor.run(["echo", "hello"], timeout_s=5)

        assert isinstance(result, CommandResult)
        assert result.exit_code == 0
        assert result.stdout == "output"
        assert result.timed_out is False

    @patch("windows_control_center.core.commands.executor.subprocess")
    def test_failed_command_check_raises(self, mock_sub: MagicMock) -> None:
        mock_proc = MagicMock()
        mock_proc.returncode = 1
        mock_proc.stdout = ""
        mock_proc.stderr = "error"
        mock_sub.run.return_value = mock_proc

        executor = CommandExecutor()
        with pytest.raises(CommandExecutionError):
            executor.run(["bad", "cmd"], check=True)

    @patch("windows_control_center.core.commands.executor.subprocess")
    def test_timeout_returns_result(self, mock_sub: MagicMock) -> None:
        mock_sub.run.side_effect = TimeoutExpired(cmd="test", timeout=1)

        executor = CommandExecutor()
        result = executor.run(["slow", "cmd"], timeout_s=1)

        assert result.timed_out is True
        assert result.exit_code == -1

    @patch("windows_control_center.core.commands.executor.subprocess")
    def test_file_not_found_raises(self, mock_sub: MagicMock) -> None:
        mock_sub.run.side_effect = FileNotFoundError("not found")

        executor = CommandExecutor()
        with pytest.raises(CommandExecutionError):
            executor.run(["nonexistent"])

    @patch("windows_control_center.core.commands.executor.subprocess")
    def test_os_error_raises(self, mock_sub: MagicMock) -> None:
        mock_sub.run.side_effect = OSError("permission denied")

        executor = CommandExecutor()
        with pytest.raises(CommandExecutionError):
            executor.run(["blocked"])
