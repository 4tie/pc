"""Winget package management service — wraps the winget CLI."""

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
    def __init__(self, executor: CommandExecutor | None = None) -> None:
        self._executor = executor or CommandExecutor()

    def list_installed(self) -> list[WingetPackage]:
        result = self._executor.run(
            [_WINGET_EXE, "list", "--accept-source-agreements"],
            timeout_s=_DEFAULT_TIMEOUT_S,
        )
        if result.exit_code != 0:
            _log.warning("winget_list_failed", stderr=result.stderr)
            return []
        return self._parse_list_output(result.stdout)

    def search(self, query: str) -> list[WingetPackage]:
        result = self._executor.run(
            [_WINGET_EXE, "search", query, "--accept-source-agreements"],
            timeout_s=_DEFAULT_TIMEOUT_S,
        )
        if result.exit_code != 0:
            _log.warning("winget_search_failed", query=query, stderr=result.stderr)
            return []
        return self._parse_list_output(result.stdout)

    def install(self, package_id: str) -> OperationResult:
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

    def uninstall(self, package_id: str) -> OperationResult:
        _log.info("winget_uninstall_requested", package_id=package_id)
        result = self._executor.run(
            [
                _WINGET_EXE, "uninstall", "--id", package_id,
                "--accept-source-agreements",
            ],
            timeout_s=300,
        )
        if result.exit_code == 0:
            return OperationResult(
                operation_id="",
                operation_name="winget_uninstall",
                status=OperationStatus.SUCCEEDED,
                message=f"Successfully uninstalled {package_id}",
                duration_ms=result.duration_ms,
            )
        return OperationResult(
            operation_id="",
            operation_name="winget_uninstall",
            status=OperationStatus.FAILED,
            message=f"Failed to uninstall {package_id}",
            technical_details=result.stderr,
            duration_ms=result.duration_ms,
        )

    def upgrade(self, package_id: str) -> OperationResult:
        _log.info("winget_upgrade_requested", package_id=package_id)
        result = self._executor.run(
            [
                _WINGET_EXE, "upgrade", "--id", package_id,
                "--accept-package-agreements",
                "--accept-source-agreements",
            ],
            timeout_s=300,
        )
        if result.exit_code == 0:
            return OperationResult(
                operation_id="",
                operation_name="winget_upgrade",
                status=OperationStatus.SUCCEEDED,
                message=f"Successfully upgraded {package_id}",
                duration_ms=result.duration_ms,
            )
        return OperationResult(
            operation_id="",
            operation_name="winget_upgrade",
            status=OperationStatus.FAILED,
            message=f"Failed to upgrade {package_id}",
            technical_details=result.stderr,
            duration_ms=result.duration_ms,
        )

    @staticmethod
    def _parse_list_output(stdout: str) -> list[WingetPackage]:
        packages: list[WingetPackage] = []
        lines = stdout.strip().splitlines()
        data_started = False
        for line in lines:
            stripped = line.strip()
            if not stripped:
                continue
            if stripped.startswith("---") or stripped.startswith("Name"):
                data_started = True
                continue
            if not data_started:
                continue
            parts = [p.strip() for p in stripped.split() if p.strip()]
            if len(parts) < 3:
                continue
            packages.append(WingetPackage(
                id=parts[0] if len(parts) > 3 else "",
                name=parts[0] if len(parts) <= 3 else parts[0],
                version=parts[1] if len(parts) > 1 else "",
                available_version=parts[2] if len(parts) > 2 else "",
                source=parts[3] if len(parts) > 3 else "",
            ))
        return packages
