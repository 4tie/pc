"""Driver service — queries and manages Windows device drivers."""

from __future__ import annotations

from typing import Any

import structlog

from windows_control_center.core.commands.executor import CommandExecutor
from windows_control_center.core.errors.base import ElevationRequiredError
from windows_control_center.core.operations.model import (
    OperationResult,
    OperationStatus,
)
from windows_control_center.domain.models.system import DriverInfo

_log: Any = structlog.get_logger(__name__)

_DEFAULT_TIMEOUT_S = 60


def _is_elevation_error(stderr: str) -> bool:
    """Check if stderr indicates an elevation/permission error."""
    elevation_indicators = [
        "requires elevation",
        "access is denied",
        "COMException",
        "not authorized",
        "administrator",
    ]
    stderr_lower = stderr.lower()
    return any(indicator in stderr_lower for indicator in elevation_indicators)


class DriverService:
    def __init__(self, executor: CommandExecutor | None = None) -> None:
        self._executor = executor or CommandExecutor()

    def list_drivers(self) -> list[DriverInfo]:
        result = self._executor.run(
            [
                "powershell.exe", "-NoProfile", "-NonInteractive", "-Command",
                "Get-WindowsDriver -Online | Select-Object ProviderName, "
                "Date, Version, ClassName, InfName, DeviceID | "
                "ConvertTo-Json",
            ],
            timeout_s=_DEFAULT_TIMEOUT_S,
        )
        if result.exit_code != 0:
            if _is_elevation_error(result.stderr):
                raise ElevationRequiredError(
                    title="Administrator Privileges Required",
                    explanation="Querying device drivers requires administrator privileges.",
                    suggested_action="Restart the application as administrator to view drivers.",
                    technical_details=result.stderr,
                )
            _log.warning("driver_list_failed", stderr=result.stderr)
            return []
        return self._parse_driver_output(result.stdout)

    def export_drivers(self, destination: str) -> OperationResult:
        _log.info("driver_export_requested", destination=destination)
        result = self._executor.run(
            [
                "dism.exe", "/online", "/export-driver", f"/destination:{destination}",
            ],
            timeout_s=300,
        )
        if result.exit_code == 0:
            return OperationResult(
                operation_id="",
                operation_name="export_drivers",
                status=OperationStatus.SUCCEEDED,
                message=f"Drivers exported to {destination}",
                duration_ms=result.duration_ms,
            )
        if _is_elevation_error(result.stderr):
            return OperationResult(
                operation_id="",
                operation_name="export_drivers",
                status=OperationStatus.FAILED,
                message="Administrator privileges required to export drivers",
                technical_details="Restart the application as administrator to export drivers.",
                duration_ms=result.duration_ms,
            )
        return OperationResult(
            operation_id="",
            operation_name="export_drivers",
            status=OperationStatus.FAILED,
            message=f"Failed to export drivers to {destination}",
            technical_details=result.stderr,
            duration_ms=result.duration_ms,
        )

    @staticmethod
    def _parse_driver_output(stdout: str) -> list[DriverInfo]:
        import json

        drivers: list[DriverInfo] = []
        try:
            data = json.loads(stdout)
        except (json.JSONDecodeError, TypeError):
            return drivers
        if isinstance(data, dict):
            data = [data]
        for item in data:
            drivers.append(DriverInfo(
                provider=str(item.get("ProviderName", "")),
                date=str(item.get("Date", "")),
                version=str(item.get("Version", "")),
                device_class=str(item.get("ClassName", "")),
                inf_name=str(item.get("InfName", "")),
                device_id=str(item.get("DeviceID", "")),
            ))
        return drivers
