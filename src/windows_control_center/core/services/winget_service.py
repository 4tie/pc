"""Winget package management service — wraps the winget CLI for installing apps."""

from __future__ import annotations

from typing import Any

import structlog

from windows_control_center.core.commands.executor import CommandExecutor
from windows_control_center.core.operations.model import (
    OperationResult,
    OperationStatus,
)
from windows_control_center.domain.models.system import WingetPackage

_log: Any = structlog.get_logger(__name__)

_WINGET_EXE = "winget.exe"
_DEFAULT_TIMEOUT_S = 120


class WingetService:
    """Service for searching and installing packages via Winget."""

    def __init__(self, executor: CommandExecutor | None = None) -> None:
        self._executor = executor or CommandExecutor()

    def search(self, query: str) -> list[WingetPackage]:
        """Search for available packages to install."""
        try:
            result = self._executor.run(
                [_WINGET_EXE, "search", query, "--accept-source-agreements"],
                timeout_s=_DEFAULT_TIMEOUT_S,
            )
        except Exception as exc:  # noqa: BLE001
            _log.warning("winget_search_failed", query=query, error=str(exc))
            return []

        if result.exit_code != 0:
            _log.warning("winget_search_failed", query=query, stderr=result.stderr)
            return []
        return self._parse_list_output(result.stdout)

    def install(self, package_id: str) -> OperationResult:
        """Install a package by ID."""
        _log.info("winget_install_requested", package_id=package_id)
        result = self._executor.run(
            [
                _WINGET_EXE, "install", "--id", package_id,
                "--accept-package-agreements",
                "--accept-source-agreements",
            ],
            timeout_s=300,
        )
        if result.exit_code == 0:
            return OperationResult(
                operation_id="",
                operation_name="winget_install",
                status=OperationStatus.SUCCEEDED,
                message=f"Successfully installed {package_id}",
                duration_ms=result.duration_ms,
            )
        return OperationResult(
            operation_id="",
            operation_name="winget_install",
            status=OperationStatus.FAILED,
            message=f"Failed to install {package_id}",
            technical_details=result.stderr,
            duration_ms=result.duration_ms,
        )

    @staticmethod
    def _parse_list_output(stdout: str) -> list[WingetPackage]:
        import re

        packages: list[WingetPackage] = []
        lines = [line.rstrip() for line in stdout.splitlines()]
        if not lines:
            return packages

        header_index = None
        for index, line in enumerate(lines):
            normalized = line.lower()
            if "name" in normalized and "version" in normalized:
                header_index = index
                break

        data_lines = lines if header_index is None else lines[header_index + 1 :]

        for line in data_lines:
            stripped = line.strip()
            if not stripped or stripped.startswith("---"):
                continue
            parts = re.split(r"\s{2,}", stripped)
            if len(parts) < 3:
                continue
            if len(parts) == 3:
                name, version, source = parts
                package_id = ""
                available = ""
            elif len(parts) == 4:
                name, version, available, source = parts
                package_id = ""
            else:
                package_id = parts[1]
                name = parts[0]
                version = parts[2]
                available = parts[3] if len(parts) > 3 else ""
                source = parts[4] if len(parts) > 4 else ""

            packages.append(WingetPackage(
                id=package_id,
                name=name,
                version=version,
                available_version=available,
                source=source,
            ))
        return packages
