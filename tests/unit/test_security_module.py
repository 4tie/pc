"""Unit tests for Security module ViewModel."""

from __future__ import annotations

from unittest.mock import MagicMock, patch

import pytest

from windows_control_center.core.operations.model import OperationStatus
from windows_control_center.core.services.security_service import SecurityService
from windows_control_center.domain.models.system import FirewallRule
from windows_control_center.modules.security.viewmodel import SecurityViewModel


@pytest.mark.unit
class TestSecurityViewModel:
    def _make_rule(self, name: str = "Rule1", direction: str = "Inbound") -> FirewallRule:
        return FirewallRule(
            name=name, direction=direction, action="Allow",
            enabled=True, profile="Domain", program="any",
        )

    @patch.object(SecurityService, "list_firewall_rules")
    def test_load_firewall_rules(self, mock_list: MagicMock) -> None:
        mock_list.return_value = [self._make_rule("Rule1"), self._make_rule("Rule2", "Outbound")]
        vm = SecurityViewModel()
        result = vm.load_firewall_rules()
        assert len(result) == 2

    def test_filter_by_name(self) -> None:
        vm = SecurityViewModel()
        vm._firewall_rules = [self._make_rule("Block Telnet"), self._make_rule("Allow HTTP")]
        result = vm.set_filter("telnet")
        assert len(result) == 1
        assert result[0].name == "Block Telnet"

    def test_filter_by_direction(self) -> None:
        vm = SecurityViewModel()
        vm._firewall_rules = [
            self._make_rule("A", "Inbound"),
            self._make_rule("B", "Outbound"),
        ]
        result = vm.set_filter("outbound")
        assert len(result) == 1
        assert result[0].name == "B"

    @patch.object(SecurityService, "enable_defender_realtime")
    def test_toggle_realtime_enable(self, mock_enable: MagicMock) -> None:
        mock_enable.return_value = MagicMock(
            status=OperationStatus.SUCCEEDED, message="OK"
        )
        vm = SecurityViewModel()
        result = vm.toggle_realtime(True)
        assert result.status == OperationStatus.SUCCEEDED

    @patch.object(SecurityService, "disable_defender_realtime")
    def test_toggle_realtime_disable(self, mock_disable: MagicMock) -> None:
        mock_disable.return_value = MagicMock(
            status=OperationStatus.SUCCEEDED, message="OK"
        )
        vm = SecurityViewModel()
        result = vm.toggle_realtime(False)
        assert result.status == OperationStatus.SUCCEEDED
