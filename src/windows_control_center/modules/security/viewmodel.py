"""Security module — ViewModel for Windows Defender and firewall management."""

from __future__ import annotations

from typing import Any

import structlog

from windows_control_center.core.operations.model import (
    OperationRequest,
    OperationResult,
    RiskLevel,
)
from windows_control_center.core.services.security_service import SecurityService
from windows_control_center.domain.models.system import FirewallRule

_log: Any = structlog.get_logger(__name__)


class SecurityViewModel:
    def __init__(self, service: SecurityService | None = None) -> None:
        self._service = service or SecurityService()
        self._defender_status: dict[str, str] = {}
        self._firewall_rules: list[FirewallRule] = []
        self._filter_text: str = ""

    def load_defender_status(self) -> dict[str, str]:
        self._defender_status = self._service.get_defender_status()
        return self._defender_status

    def load_firewall_rules(self) -> list[FirewallRule]:
        self._firewall_rules = self._service.list_firewall_rules()
        return self.get_filtered_rules()

    def get_filtered_rules(self) -> list[FirewallRule]:
        if not self._filter_text:
            return list(self._firewall_rules)
        lower = self._filter_text.lower()
        return [
            r for r in self._firewall_rules
            if lower in r.name.lower()
            or lower in r.direction.lower()
            or lower in r.action.lower()
        ]

    def set_filter(self, text: str) -> list[FirewallRule]:
        self._filter_text = text
        return self.get_filtered_rules()

    def toggle_realtime(self, enable: bool) -> OperationResult:
        if enable:
            request = OperationRequest(
                operation_name="enable_defender_realtime",
                module_id="security",
                risk_level=RiskLevel.MODERATE,
                description="Enable Windows Defender real-time protection",
            )
            _log.info("defender_realtime_enable", op_id=request.operation_id)
            return self._service.enable_defender_realtime()
        request = OperationRequest(
            operation_name="disable_defender_realtime",
            module_id="security",
            risk_level=RiskLevel.HIGH,
            description="Disable Windows Defender real-time protection",
        )
        _log.info("defender_realtime_disable", op_id=request.operation_id)
        return self._service.disable_defender_realtime()

    def refresh(self) -> dict[str, str]:
        return self.load_defender_status()
