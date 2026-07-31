"""Services module — ViewModel for Windows service management."""

from __future__ import annotations

from typing import Any

import structlog
from PySide6.QtCore import QObject, Signal

from windows_control_center.core.commands.executor import CommandExecutor
from windows_control_center.core.operations.manager import OperationManager
from windows_control_center.core.operations.model import (
    OperationRequest,
    OperationResult,
    RiskLevel,
)
from windows_control_center.core.services.windows_service import WindowsServiceManager
from windows_control_center.domain.models.system import ServiceInfo

_log: Any = structlog.get_logger(__name__)


class ServicesViewModel(QObject):
    # Signals for async operations
    services_loaded = Signal(list)  # list[ServiceInfo]
    loading_changed = Signal(bool)  # is_loading
    operation_finished = Signal(object)  # OperationResult
    operation_failed = Signal(object)  # Exception

    def __init__(
        self,
        manager: WindowsServiceManager | None = None,
        operation_manager: OperationManager | None = None,
        parent: QObject | None = None,
    ) -> None:
        super().__init__(parent)
        self._manager = manager or WindowsServiceManager(
            executor=CommandExecutor(),
            operation_manager=operation_manager,
        )
        self._operation_manager = operation_manager
        self._services: list[ServiceInfo] = []
        self._filter_text: str = ""
        self._loading = False

        # Connect to operation manager signals for async operation results
        if self._operation_manager:
            self._operation_manager.operation_finished.connect(self._on_operation_finished)
            self._operation_manager.operation_failed.connect(self._on_operation_error)

    def load_services(self) -> list[ServiceInfo]:
        """Synchronous method - kept for backward compatibility."""
        self._services = self._manager.list_services()
        return self.get_filtered_services()

    def load_services_async(self) -> None:
        """Async method - emits services_loaded signal when complete."""
        self._set_loading(True)
        self._manager.list_services_async()

    def _on_operation_finished(self, operation_id: str, result: Any) -> None:
        """Handle operation completion from OperationManager."""
        if operation_id == "list_services":
            try:
                services = self._manager.parse_services_result(result)
                self._services = services
                self._set_loading(False)
                self.services_loaded.emit(self.get_filtered_services())
            except Exception as exc:
                _log.error("parse_services_failed", error=str(exc))
                self._set_loading(False)
                self.operation_failed.emit(exc)

    def _on_operation_error(self, operation_id: str, error: Exception) -> None:
        """Handle operation failure from OperationManager."""
        if operation_id == "list_services":
            _log.error("operation_failed", operation_id=operation_id, error=str(error))
            self._set_loading(False)
            self.operation_failed.emit(error)

    def _set_loading(self, loading: bool) -> None:
        """Set loading state and emit signal if changed."""
        if self._loading != loading:
            self._loading = loading
            self.loading_changed.emit(loading)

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

    def restart_service(self, name: str) -> OperationResult:
        request = OperationRequest(
            operation_name="restart_service",
            module_id="services",
            risk_level=RiskLevel.MODERATE,
            description=f"Restart Windows service '{name}'",
            target=name,
        )
        _log.info("service_restart_requested", name=name, op_id=request.operation_id)
        return self._manager.restart_service(name)

    def pause_service(self, name: str) -> OperationResult:
        request = OperationRequest(
            operation_name="pause_service",
            module_id="services",
            risk_level=RiskLevel.MODERATE,
            description=f"Pause Windows service '{name}'",
            target=name,
        )
        _log.info("service_pause_requested", name=name, op_id=request.operation_id)
        return self._manager.pause_service(name)

    def resume_service(self, name: str) -> OperationResult:
        request = OperationRequest(
            operation_name="resume_service",
            module_id="services",
            risk_level=RiskLevel.MODERATE,
            description=f"Resume Windows service '{name}'",
            target=name,
        )
        _log.info("service_resume_requested", name=name, op_id=request.operation_id)
        return self._manager.resume_service(name)

    def refresh(self) -> list[ServiceInfo]:
        return self.load_services()
