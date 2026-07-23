"""Startup module — ViewModel for startup item management."""

from __future__ import annotations

from typing import Any

import structlog

from windows_control_center.core.operations.model import (
    OperationRequest,
    OperationResult,
    RiskLevel,
)
from windows_control_center.core.services.startup_service import StartupService
from windows_control_center.domain.models.system import StartupItem

_log: Any = structlog.get_logger(__name__)


class StartupViewModel:
    def __init__(self, service: StartupService | None = None) -> None:
        self._service = service or StartupService()
        self._items: list[StartupItem] = []
        self._filter_text: str = ""

    def load_items(self) -> list[StartupItem]:
        self._items = self._service.list_startup_items()
        return self.get_filtered_items()

    def get_filtered_items(self) -> list[StartupItem]:
        if not self._filter_text:
            return list(self._items)
        lower = self._filter_text.lower()
        return [
            i for i in self._items
            if lower in i.name.lower()
            or lower in i.location.lower()
            or lower in i.command.lower()
        ]

    def set_filter(self, text: str) -> list[StartupItem]:
        self._filter_text = text
        return self.get_filtered_items()

    def enable_item(self, name: str) -> OperationResult:
        request = OperationRequest(
            operation_name="enable_startup_item",
            module_id="startup",
            risk_level=RiskLevel.MODERATE,
            description=f"Enable startup item '{name}'",
            target=name,
        )
        _log.info("startup_enable_requested", name=name, op_id=request.operation_id)
        return self._service.enable_startup_item(name)

    def disable_item(self, name: str) -> OperationResult:
        request = OperationRequest(
            operation_name="disable_startup_item",
            module_id="startup",
            risk_level=RiskLevel.MODERATE,
            description=f"Disable startup item '{name}'",
            target=name,
        )
        _log.info("startup_disable_requested", name=name, op_id=request.operation_id)
        return self._service.disable_startup_item(name)

    def refresh(self) -> list[StartupItem]:
        return self.load_items()
