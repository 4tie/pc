"""Process management service.

Typed interface over psutil for listing, inspecting, and terminating processes.
All methods return domain models or OperationResult — never raw psutil objects.
"""

from __future__ import annotations

import psutil
import structlog

from windows_control_center.core.errors.base import ProcessOperationError
from windows_control_center.core.operations.model import (
    OperationResult,
    OperationStatus,
    RiskLevel,
)
from windows_control_center.domain.models.system import ProcessInfo

_log: structlog.stdlib.BoundLogger = structlog.get_logger(__name__)


_PROCESS_FIELDS = [
    "pid", "name", "cpu_percent", "memory_info",
    "status", "username", "create_time", "cmdline",
]


class ProcessService:
    risk_level = RiskLevel.READ_ONLY

    def list_processes(self) -> list[ProcessInfo]:
        processes: list[ProcessInfo] = []
        for proc in psutil.process_iter(_PROCESS_FIELDS):
            try:
                info = proc.info
                mem_bytes = info.get("memory_info")
                mem_mb = round(mem_bytes.rss / (1024**2), 1) if mem_bytes else 0.0
                cmdline_list = info.get("cmdline") or []
                cmd = " ".join(cmdline_list) if isinstance(cmdline_list, list) else ""
                processes.append(
                    ProcessInfo(
                        pid=info.get("pid", 0),
                        name=info.get("name", ""),
                        cpu_percent=info.get("cpu_percent", 0.0) or 0.0,
                        memory_mb=mem_mb,
                        status=info.get("status", ""),
                        username=info.get("username") or "",
                        create_time=info.get("create_time", 0.0) or 0.0,
                        command_line=cmd,
                    )
                )
            except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                continue
        return processes

    def get_process(self, pid: int) -> ProcessInfo:
        try:
            proc = psutil.Process(pid)
            info = proc.as_dict(_PROCESS_FIELDS)
            mem_bytes = info.get("memory_info")
            mem_mb = round(mem_bytes.rss / (1024**2), 1) if mem_bytes else 0.0
            cmdline_list = info.get("cmdline") or []
            return ProcessInfo(
                pid=info.get("pid", pid),
                name=info.get("name", ""),
                cpu_percent=info.get("cpu_percent", 0.0) or 0.0,
                memory_mb=mem_mb,
                status=info.get("status", ""),
                username=info.get("username") or "",
                create_time=info.get("create_time", 0.0) or 0.0,
                command_line=" ".join(cmdline_list) if isinstance(cmdline_list, list) else "",
            )
        except psutil.NoSuchProcess as exc:
            raise ProcessOperationError(
                title="Process not found",
                explanation=f"No process with PID {pid} exists.",
                suggested_action="Verify the process ID is correct.",
                technical_details=str(exc),
            ) from exc
        except psutil.AccessDenied as exc:
            raise ProcessOperationError(
                title="Access denied",
                explanation=f"Cannot access process {pid}: insufficient privileges.",
                suggested_action="Run as administrator to access this process.",
                technical_details=str(exc),
            ) from exc

    def terminate_process(self, pid: int) -> OperationResult:
        try:
            proc = psutil.Process(pid)
            name = proc.name()
            proc.terminate()
            try:
                proc.wait(timeout=5)
            except psutil.TimeoutExpired:
                proc.kill()

            _log.info("process_terminated", pid=pid, name=name)
            return OperationResult(
                operation_id="",
                operation_name="terminate_process",
                status=OperationStatus.SUCCEEDED,
                message=f"Process '{name}' (PID {pid}) has been terminated.",
            )
        except psutil.NoSuchProcess:
            return OperationResult(
                operation_id="",
                operation_name="terminate_process",
                status=OperationStatus.FAILED,
                message=f"No process with PID {pid} exists.",
                error_title="Process not found",
                error_explanation=f"No process with PID {pid} exists.",
            )
        except psutil.AccessDenied as exc:
            return OperationResult(
                operation_id="",
                operation_name="terminate_process",
                status=OperationStatus.FAILED,
                message=f"Access denied for PID {pid}.",
                error_title="Access denied",
                error_explanation="Insufficient privileges to terminate this process.",
                technical_details=str(exc),
            )
