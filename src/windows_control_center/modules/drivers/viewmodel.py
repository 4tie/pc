"""Drivers module — ViewModel for querying and exporting device drivers."""

from __future__ import annotations

from typing import Any

import structlog

from windows_control_center.core.operations.model import (
    OperationRequest,
    OperationResult,
    RiskLevel,
)
from windows_control_center.core.services.driver_service import DriverService
from windows_control_center.domain.models.system import DriverInfo

_log: Any = structlog.get_logger(__name__)


class DriverViewModel:
    def __init__(self, service: DriverService | None = None) -> None:
        self._service = service or DriverService()
        self._drivers: list[DriverInfo] = []
        self._filter_text: str = ""

    def load_drivers(self) -> list[DriverInfo]:
        self._drivers = self._service.list_drivers()
        return self.get_filtered_drivers()

    def get_filtered_drivers(self) -> list[DriverInfo]:
        if not self._filter_text:
            return list(self._drivers)
        lower = self._filter_text.lower()
        return [
            d for d in self._drivers
            if lower in d.provider.lower()
            or lower in d.device_class.lower()
            or lower in d.inf_name.lower()
            or lower in d.device_id.lower()
        ]

    def set_filter(self, text: str) -> list[DriverInfo]:
        self._filter_text = text
        return self.get_filtered_drivers()

    def export_drivers(self, destination: str) -> OperationResult:
        request = OperationRequest(
            operation_name="export_drivers",
            module_id="drivers",
            risk_level=RiskLevel.MODERATE,
            description=f"Export drivers to '{destination}'",
            target=destination,
        )
        _log.info(
            "driver_export_requested",
            destination=destination,
            op_id=request.operation_id,
        )
        return self._service.export_drivers(destination)

    def refresh(self) -> list[DriverInfo]:
        return self.load_drivers()
