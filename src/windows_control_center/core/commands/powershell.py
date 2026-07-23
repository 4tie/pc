"""Controlled PowerShell execution service.

Routes through CommandExecutor. Validates script paths. Uses -ExecutionPolicy Bypass.
"""

from __future__ import annotations

from pathlib import Path

import structlog

from windows_control_center.core.commands.executor import CommandExecutor
from windows_control_center.core.errors.base import PowerShellExecutionError
from windows_control_center.domain.models.system import CommandResult

_log: structlog.stdlib.BoundLogger = structlog.get_logger(__name__)

_POWERSHELL_EXE = "powershell.exe"
_DEFAULT_TIMEOUT_S = 60


class PowerShellService:
    def __init__(self, executor: CommandExecutor | None = None) -> None:
        self._executor = executor or CommandExecutor()

    def run_script(
        self,
        script_path: str | Path,
        *,
        args: list[str] | None = None,
        timeout_s: int = _DEFAULT_TIMEOUT_S,
    ) -> CommandResult:
        path = Path(script_path)
        if not path.exists():
            raise PowerShellExecutionError(
                title="Script not found",
                explanation=f"The PowerShell script '{path}' does not exist.",
                suggested_action="Verify the script path is correct.",
                technical_details=f"Resolved path: {path.resolve()}",
            )

        if path.suffix.lower() != ".ps1":
            raise PowerShellExecutionError(
                title="Invalid script type",
                explanation=f"The file '{path.name}' is not a PowerShell script (.ps1).",
                suggested_action="Provide a valid .ps1 file.",
                technical_details=f"File extension: {path.suffix}",
            )

        cmd = [
            _POWERSHELL_EXE,
            "-NoProfile",
            "-NonInteractive",
            "-ExecutionPolicy", "Bypass",
            "-File", str(path),
        ]
        if args:
            cmd.extend(args)

        _log.debug("powershell_script_executing", path=str(path), args=args or [])
        return self._executor.run(cmd, timeout_s=timeout_s)

    def run_command(
        self,
        command: str,
        *,
        timeout_s: int = _DEFAULT_TIMEOUT_S,
    ) -> CommandResult:
        if not command.strip():
            raise PowerShellExecutionError(
                title="Empty command",
                explanation="No PowerShell command was provided.",
                suggested_action="Provide a valid PowerShell command.",
            )

        cmd = [
            _POWERSHELL_EXE,
            "-NoProfile",
            "-NonInteractive",
            "-Command", command,
        ]

        _log.debug("powershell_command_executing", command=command[:100])
        return self._executor.run(cmd, timeout_s=timeout_s)
