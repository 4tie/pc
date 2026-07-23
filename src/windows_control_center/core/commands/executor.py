"""Controlled command execution service.

All subprocess calls route through CommandExecutor. No shell=True by default.
Timeouts are enforced. Results are structured as CommandResult.
"""

from __future__ import annotations

import subprocess
import time
from subprocess import TimeoutExpired as _TimeoutExpired

import structlog

from windows_control_center.core.errors.base import (
    CommandExecutionError,
)
from windows_control_center.domain.models.system import CommandResult

_log: structlog.stdlib.BoundLogger = structlog.get_logger(__name__)

_DEFAULT_TIMEOUT_S = 30


class CommandExecutor:
    def run(
        self,
        args: list[str],
        *,
        timeout_s: int = _DEFAULT_TIMEOUT_S,
        capture_output: bool = True,
        check: bool = False,
        cwd: str | None = None,
    ) -> CommandResult:
        if not args:
            raise CommandExecutionError(
                title="Empty command",
                explanation="No command arguments were provided.",
                suggested_action="Provide at least one command argument.",
            )

        _log.debug("command_executing", args=args[0], timeout=timeout_s)
        start = time.monotonic()

        try:
            proc = subprocess.run(  # noqa: S603
                args,
                capture_output=capture_output,
                text=True,
                timeout=timeout_s,
                cwd=cwd,
                shell=False,
            )
            duration_ms = int((time.monotonic() - start) * 1000)

            if check and proc.returncode != 0:
                raise CommandExecutionError(
                    title="Command failed",
                    explanation=f"Command '{args[0]}' exited with code {proc.returncode}.",
                    suggested_action="Check the command arguments and try again.",
                    technical_details=proc.stderr[:500] if proc.stderr else "",
                )

            return CommandResult(
                exit_code=proc.returncode,
                stdout=proc.stdout or "",
                stderr=proc.stderr or "",
                duration_ms=duration_ms,
            )

        except _TimeoutExpired as exc:
            duration_ms = int((time.monotonic() - start) * 1000)
            _log.warning("command_timeout", args=args[0], timeout=timeout_s)
            return CommandResult(
                exit_code=-1,
                stdout="",
                stderr=str(exc),
                duration_ms=duration_ms,
                timed_out=True,
            )

        except FileNotFoundError as exc:
            raise CommandExecutionError(
                title="Command not found",
                explanation=f"The executable '{args[0]}' was not found.",
                suggested_action="Verify the command is installed and on PATH.",
                technical_details=str(exc),
            ) from exc

        except OSError as exc:
            raise CommandExecutionError(
                title="Command execution error",
                explanation=f"Failed to execute '{args[0]}': {exc}",
                suggested_action="Check file permissions and try again.",
                technical_details=str(exc),
            ) from exc
