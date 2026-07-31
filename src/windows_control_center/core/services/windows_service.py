"""Windows service management service.

Typed interface over subprocess (sc.exe) for listing, starting, and stopping
Windows services. Returns domain models — never raw command output.
"""

from __future__ import annotations

from typing import Any

import structlog

from windows_control_center.core.commands.executor import CommandExecutor
from windows_control_center.core.errors.base import ServiceOperationError
from windows_control_center.core.operations.manager import OperationManager
from windows_control_center.core.operations.model import (
    OperationResult,
    OperationStatus,
    RiskLevel,
)
from windows_control_center.domain.models.system import ServiceInfo

_log: Any = structlog.get_logger(__name__)

_SC_EXE = "sc.exe"

_START_TYPE_MAP = {
    0: "BOOT",
    1: "SYSTEM",
    2: "AUTO",
    3: "MANUAL",
    4: "DISABLED",
}

_START_TYPE_STRING_MAP = {
    "Automatic": "AUTO",
    "Manual": "MANUAL",
    "Disabled": "DISABLED",
    "Boot": "BOOT",
    "System": "SYSTEM",
}

_STATUS_MAP = {
    1: "STOPPED",
    2: "START_PENDING",
    3: "STOP_PENDING",
    4: "RUNNING",
    5: "CONTINUE_PENDING",
    6: "PAUSE_PENDING",
    7: "PAUSED",
}

_STATUS_STRING_MAP = {
    "Running": "RUNNING",
    "Stopped": "STOPPED",
    "StartPending": "START_PENDING",
    "StopPending": "STOP_PENDING",
    "ContinuePending": "CONTINUE_PENDING",
    "PausePending": "PAUSE_PENDING",
    "Paused": "PAUSED",
}


class WindowsServiceManager:
    risk_level = RiskLevel.MODERATE

    def __init__(
        self,
        executor: CommandExecutor | None = None,
        operation_manager: OperationManager | None = None,
    ) -> None:
        self._executor = executor or CommandExecutor()
        self._operation_manager = operation_manager

    def list_services(self) -> list[ServiceInfo]:
        """Synchronous method - fetches services via PowerShell for full data."""
        ps_script = (
            "Get-Service | Select-Object Name, Status, StartType, DisplayName, "
            "ProcessId | ConvertTo-Json"
        )
        result = self._executor.run(
            ["powershell", "-NoProfile", "-Command", ps_script],
            timeout_s=30,
        )
        if result.exit_code != 0:
            raise ServiceOperationError(
                title="Failed to list services",
                explanation="The service query command returned an error.",
                suggested_action="Try running as administrator.",
                technical_details=result.stderr[:500],
            )
        return self._parse_ps_services(result.stdout)

    def list_services_async(self) -> str:
        """Async method - delegates to OperationManager. Returns operation ID."""
        if not self._operation_manager:
            _log.warning("operation_manager_not_set")
            return ""

        ps_script = (
            "Get-Service | Select-Object Name, Status, StartType, DisplayName, "
            "ProcessId | ConvertTo-Json"
        )

        def _fetch() -> Any:
            return self._executor.run(
                ["powershell", "-NoProfile", "-Command", ps_script],
                timeout_s=30,
            )

        self._operation_manager.execute_operation("list_services", _fetch)
        return "list_services"

    def parse_services_result(self, result: Any) -> list[ServiceInfo]:
        """Parse the result of a list_services operation into ServiceInfo list."""
        if hasattr(result, "stdout"):
            return self._parse_ps_services(result.stdout)
        return []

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

    def restart_service(self, name: str) -> OperationResult:
        """Restart a service by stopping and starting it."""
        stop_result = self.stop_service(name)
        if stop_result.status != OperationStatus.SUCCEEDED:
            return stop_result

        start_result = self.start_service(name)
        if start_result.status != OperationStatus.SUCCEEDED:
            return start_result

        _log.info("service_restarted", name=name)
        return OperationResult(
            operation_id="",
            operation_name="restart_service",
            status=OperationStatus.SUCCEEDED,
            message=f"Service '{name}' has been restarted.",
        )

    def pause_service(self, name: str) -> OperationResult:
        result = self._executor.run([_SC_EXE, "pause", name], timeout_s=30)
        if result.exit_code != 0:
            return OperationResult(
                operation_id="",
                operation_name="pause_service",
                status=OperationStatus.FAILED,
                message=f"Failed to pause service '{name}'.",
                error_title="Service pause failed",
                error_explanation=f"Could not pause service '{name}'.",
                technical_details=result.stderr[:500],
            )
        _log.info("service_paused", name=name)
        return OperationResult(
            operation_id="",
            operation_name="pause_service",
            status=OperationStatus.SUCCEEDED,
            message=f"Service '{name}' has been paused.",
        )

    def resume_service(self, name: str) -> OperationResult:
        result = self._executor.run([_SC_EXE, "continue", name], timeout_s=30)
        if result.exit_code != 0:
            return OperationResult(
                operation_id="",
                operation_name="resume_service",
                status=OperationStatus.FAILED,
                message=f"Failed to resume service '{name}'.",
                error_title="Service resume failed",
                error_explanation=f"Could not resume service '{name}'.",
                technical_details=result.stderr[:500],
            )
        _log.info("service_resumed", name=name)
        return OperationResult(
            operation_id="",
            operation_name="resume_service",
            status=OperationStatus.SUCCEEDED,
            message=f"Service '{name}' has been resumed.",
        )

    def _parse_sc_query(self, output: str) -> list[ServiceInfo]:
        services: list[ServiceInfo] = []
        current: dict[str, str] = {}

        for line in output.splitlines():
            stripped = line.strip()
            if not stripped or ":" not in stripped:
                continue
            key, _, value = stripped.partition(":")
            key = key.strip()
            value = value.strip()
            if key == "SERVICE_NAME":
                if current:
                    services.append(self._make_service(current))
                current = {"name": value}
            elif key == "DISPLAY_NAME":
                current["display_name"] = value
            elif key == "STATE":
                current["status"] = self._parse_state(value)
            elif key == "START_TYPE":
                current["start_type"] = self._parse_start_type(value)
            elif key == "PID":
                current["pid"] = value

        if current:
            services.append(self._make_service(current))

        return services

    def _parse_ps_services(self, output: str) -> list[ServiceInfo]:
        """Parse PowerShell Get-Service JSON output into ServiceInfo list."""
        import json

        try:
            data = json.loads(output)
        except (json.JSONDecodeError, TypeError):
            return []

        if isinstance(data, dict):
            data = [data]

        services: list[ServiceInfo] = []
        for item in data:
            if not isinstance(item, dict):
                continue
            name = item.get("Name", "")
            if not name:
                continue
            raw_status = item.get("Status")
            if isinstance(raw_status, int):
                status = _STATUS_MAP.get(raw_status, "UNKNOWN")
            else:
                status = _STATUS_STRING_MAP.get(str(raw_status or ""), str(raw_status or "UNKNOWN"))
            raw_start = item.get("StartType")
            if isinstance(raw_start, int):
                start_type = _START_TYPE_MAP.get(raw_start, "UNKNOWN")
            else:
                raw_start_str = str(raw_start or "")
                start_type = _START_TYPE_STRING_MAP.get(raw_start_str, raw_start_str or "UNKNOWN")
            pid = item.get("ProcessId")
            services.append(ServiceInfo(
                name=name,
                display_name=item.get("DisplayName", ""),
                status=status,
                start_type=start_type,
                pid=pid if isinstance(pid, int) else None,
                description="",
            ))
        return services

    def get_service_with_pid(self, name: str) -> ServiceInfo:
        """Query individual service to get PID information."""
        result = self._executor.run([_SC_EXE, "query", name], timeout_s=10)
        if result.exit_code != 0:
            return self.get_service(name)

        services = self._parse_sc_query(result.stdout)
        if not services:
            return self.get_service(name)

        for line in result.stdout.splitlines():
            line = line.strip()
            if line.startswith("PID:"):
                pid_str = line.split(":", 1)[1].strip()
                pid = int(pid_str) if pid_str.isdigit() else None
                service = services[0]
                return ServiceInfo(
                    name=service.name,
                    display_name=service.display_name,
                    status=service.status,
                    start_type=service.start_type,
                    pid=pid,
                    description=service.description,
                )

        return services[0]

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

    def _parse_state(self, state_line: str) -> str:
        """Parse sc.exe STATE field to extract status."""
        parts = state_line.split()
        if len(parts) >= 2:
            state_code = parts[0]
            state_map = {
                "1": "STOPPED",
                "2": "START_PENDING",
                "3": "STOP_PENDING",
                "4": "RUNNING",
                "5": "CONTINUE_PENDING",
                "6": "PAUSE_PENDING",
                "7": "PAUSED",
            }
            return state_map.get(state_code, parts[1])
        return state_line

    def _parse_start_type(self, start_line: str) -> str:
        """Parse sc.exe START_TYPE field to extract start type."""
        parts = start_line.split()
        if len(parts) >= 2:
            type_code = parts[0]
            type_map = {
                "0": "BOOT",
                "1": "SYSTEM",
                "2": "AUTO",
                "3": "MANUAL",
                "4": "DISABLED",
            }
            return type_map.get(type_code, parts[-1])
        return start_line
