"""Task Manager module — ViewModel for process management."""

from __future__ import annotations

from typing import Any

import structlog

from windows_control_center.core.operations.model import (
    OperationRequest,
    OperationResult,
    RiskLevel,
)
from windows_control_center.core.services.process_service import ProcessService
from windows_control_center.domain.models.system import ProcessInfo

_log: Any = structlog.get_logger(__name__)


class TaskManagerViewModel:
    def __init__(self, service: ProcessService | None = None) -> None:
        self._service = service or ProcessService()
        self._processes: list[ProcessInfo] = []
        self._filter_text: str = ""

    def load_processes(self) -> list[ProcessInfo]:
        self._processes = self._service.list_processes()
        return self.get_filtered_processes()

    def get_filtered_processes(self) -> list[ProcessInfo]:
        if not self._filter_text:
            return list(self._processes)
        lower = self._filter_text.lower()
        return [
            p for p in self._processes
            if lower in p.name.lower()
            or lower in p.username.lower()
            or lower in str(p.pid)
        ]

    def set_filter(self, text: str) -> list[ProcessInfo]:
        self._filter_text = text
        return self.get_filtered_processes()

    def terminate_process(self, pid: int) -> OperationResult:
        request = OperationRequest(
            operation_name="terminate_process",
            module_id="task_manager",
            risk_level=RiskLevel.HIGH,
            description=f"Terminate process with PID {pid}",
            target=str(pid),
        )
        _log.info(
            "process_terminate_requested", pid=pid, op_id=request.operation_id
        )
        return self._service.terminate_process(pid)

    def refresh(self) -> list[ProcessInfo]:
        return self.load_processes()
