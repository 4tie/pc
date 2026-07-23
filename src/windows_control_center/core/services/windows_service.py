"""Windows service management service.

Typed interface over subprocess (sc.exe) for listing, starting, and stopping
Windows services. Returns domain models — never raw command output.
"""

from __future__ import annotations

import structlog

from windows_control_center.core.commands.executor import CommandExecutor
from windows_control_center.core.errors.base import ServiceOperationError
from windows_control_center.core.operations.model import (
    OperationResult,
    OperationStatus,
    RiskLevel,
)
from windows_control_center.domain.models.system import ServiceInfo

_log: structlog.stdlib.BoundLogger = structlog.get_logger(__name__)

_SC_EXE = "sc.exe"


class WindowsServiceManager:
    risk_level = RiskLevel.MODERATE

    def __init__(self, executor: CommandExecutor | None = None) -> None:
        self._executor = executor or CommandExecutor()

    def list_services(self) -> list[ServiceInfo]:
        result = self._executor.run(
            [_SC_EXE, "query", "type=", "service", "state=", "all"],
            timeout_s=15,
        )
        if result.exit_code != 0:
            raise ServiceOperationError(
                title="Failed to list services",
                explanation="The service query command returned an error.",
                suggested_action="Try running as administrator.",
                technical_details=result.stderr[:500],
            )
        return self._parse_sc_query(result.stdout)

    def get_service(self, name: str) -> ServiceInfo:
        result = self._executor.run(
            [_SC_EXE, "query", name],
            timeout_s=10,
        )
        if result.exit_code != 0:
            raise ServiceOperationError(
                title="Service not found",
                explanation=f"The service '{name}' was not found.",
                suggested_action="Verify the service name is correct.",
                technical_details=result.stderr[:500],
            )
        services = self._parse_sc_query(result.stdout)
        if not services:
            raise ServiceOperationError(
                title="Service not found",
                explanation=f"No service matching '{name}' was found.",
                suggested_action="Check the service name.",
            )
        return services[0]

    def start_service(self, name: str) -> OperationResult:
        result = self._executor.run([_SC_EXE, "start", name], timeout_s=30)
        if result.exit_code != 0:
            return OperationResult(
                operation_id="",
                operation_name="start_service",
                status=OperationStatus.FAILED,
                message=f"Failed to start service '{name}'.",
                error_title="Service start failed",
                error_explanation=f"Could not start service '{name}'.",
                technical_details=result.stderr[:500],
            )
        _log.info("service_started", name=name)
        return OperationResult(
            operation_id="",
            operation_name="start_service",
            status=OperationStatus.SUCCEEDED,
            message=f"Service '{name}' has been started.",
        )

    def stop_service(self, name: str) -> OperationResult:
        result = self._executor.run([_SC_EXE, "stop", name], timeout_s=30)
        if result.exit_code != 0:
            return OperationResult(
                operation_id="",
                operation_name="stop_service",
                status=OperationStatus.FAILED,
                message=f"Failed to stop service '{name}'.",
                error_title="Service stop failed",
                error_explanation=f"Could not stop service '{name}'.",
                technical_details=result.stderr[:500],
            )
        _log.info("service_stopped", name=name)
        return OperationResult(
            operation_id="",
            operation_name="stop_service",
            status=OperationStatus.SUCCEEDED,
            message=f"Service '{name}' has been stopped.",
        )

    def _parse_sc_query(self, output: str) -> list[ServiceInfo]:
        services: list[ServiceInfo] = []
        current: dict[str, str] = {}

        for line in output.splitlines():
            line = line.strip()
            if line.startswith("SERVICE_NAME:"):
                if current:
                    services.append(self._make_service(current))
                current = {"name": line.split(":", 1)[1].strip()}
            elif line.startswith("DISPLAY_NAME:"):
                current["display_name"] = line.split(":", 1)[1].strip()
            elif line.startswith("STATE:"):
                current["status"] = line.split(":", 1)[1].strip()
            elif line.startswith("START_TYPE:"):
                current["start_type"] = line.split(":", 1)[1].strip()
            elif line.startswith("PID:"):
                current["pid"] = line.split(":", 1)[1].strip()

        if current:
            services.append(self._make_service(current))

        return services

    def _make_service(self, fields: dict[str, str]) -> ServiceInfo:
        pid_str = fields.get("pid", "")
        pid = int(pid_str) if pid_str.isdigit() else None
        return ServiceInfo(
            name=fields.get("name", ""),
            display_name=fields.get("display_name", ""),
            status=fields.get("status", "UNKNOWN"),
            start_type=fields.get("start_type", "UNKNOWN"),
            pid=pid,
            description="",
        )
