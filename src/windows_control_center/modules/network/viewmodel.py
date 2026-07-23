"""Network module — ViewModel for network diagnostics and management."""

from __future__ import annotations

from typing import Any

import structlog

from windows_control_center.core.operations.model import (
    OperationRequest,
    OperationResult,
    RiskLevel,
)
from windows_control_center.core.services.network_service import NetworkService
from windows_control_center.domain.models.system import NetworkAdapter

_log: Any = structlog.get_logger(__name__)


class NetworkViewModel:
    def __init__(self, service: NetworkService | None = None) -> None:
        self._service = service or NetworkService()
        self._adapters: list[NetworkAdapter] = []
        self._filter_text: str = ""

    def load_adapters(self) -> list[NetworkAdapter]:
        self._adapters = self._service.list_adapters()
        return self.get_filtered_adapters()

    def get_filtered_adapters(self) -> list[NetworkAdapter]:
        if not self._filter_text:
            return list(self._adapters)
        lower = self._filter_text.lower()
        return [
            a for a in self._adapters
            if lower in a.name.lower()
            or lower in a.status.lower()
            or lower in a.ip_address.lower()
        ]

    def set_filter(self, text: str) -> list[NetworkAdapter]:
        self._filter_text = text
        return self.get_filtered_adapters()

    def flush_dns(self) -> OperationResult:
        request = OperationRequest(
            operation_name="flush_dns",
            module_id="network",
            risk_level=RiskLevel.LOW,
            description="Flush DNS cache",
        )
        _log.info("dns_flush_requested", op_id=request.operation_id)
        return self._service.flush_dns()

    def reset_tcp_ip(self) -> OperationResult:
        request = OperationRequest(
            operation_name="reset_tcp_ip",
            module_id="network",
            risk_level=RiskLevel.HIGH,
            description="Reset TCP/IP stack",
        )
        _log.info("tcp_ip_reset_requested", op_id=request.operation_id)
        return self._service.reset_tcp_ip()

    def refresh(self) -> list[NetworkAdapter]:
        return self.load_adapters()
