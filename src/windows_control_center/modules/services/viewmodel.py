"""Services module — ViewModel for Windows service management."""

from __future__ import annotations

from typing import Any

import structlog

from windows_control_center.core.commands.executor import CommandExecutor
from windows_control_center.core.operations.model import (
    OperationRequest,
    OperationResult,
    RiskLevel,
)
from windows_control_center.core.services.windows_service import WindowsServiceManager
from windows_control_center.domain.models.system import ServiceInfo

_log: Any = structlog.get_logger(__name__)


class ServicesViewModel:
    def __init__(
        self,
        manager: WindowsServiceManager | None = None,
    ) -> None:
        self._manager = manager or WindowsServiceManager(executor=CommandExecutor())
        self._services: list[ServiceInfo] = []
        self._filter_text: str = ""

    def load_services(self) -> list[ServiceInfo]:
        self._services = self._manager.list_services()
        return self.get_filtered_services()

    def get_filtered_services(self) -> list[ServiceInfo]:
        if not self._filter_text:
            return list(self._services)
        lower = self._filter_text.lower()
        return [
            s for s in self._services
            if lower in s.name.lower()
            or lower in s.display_name.lower()
            or lower in s.status.lower()
        ]

    def set_filter(self, text: str) -> list[ServiceInfo]:
        self._filter_text = text
        return self.get_filtered_services()

    def start_service(self, name: str) -> OperationResult:
        request = OperationRequest(
            operation_name="start_service",
            module_id="services",
            risk_level=RiskLevel.MODERATE,
            description=f"Start Windows service '{name}'",
            target=name,
        )
        _log.info("service_start_requested", name=name, op_id=request.operation_id)
        return self._manager.start_service(name)

    def stop_service(self, name: str) -> OperationResult:
        request = OperationRequest(
            operation_name="stop_service",
            module_id="services",
            risk_level=RiskLevel.MODERATE,
            description=f"Stop Windows service '{name}'",
            target=name,
        )
        _log.info("service_stop_requested", name=name, op_id=request.operation_id)
        return self._manager.stop_service(name)

    def refresh(self) -> list[ServiceInfo]:
        return self.load_services()
