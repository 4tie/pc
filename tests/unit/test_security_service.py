"""Unit tests for Security service."""

from __future__ import annotations

from unittest.mock import MagicMock

import pytest

from windows_control_center.core.services.security_service import SecurityService
from windows_control_center.domain.models.system import CommandResult


@pytest.mark.unit
class TestSecurityService:
    def _make_result(self, stdout: str = "", exit_code: int = 0) -> CommandResult:
        return CommandResult(exit_code=exit_code, stdout=stdout, stderr="", duration_ms=100)

    def _make_svc(self, result: CommandResult) -> SecurityService:
        executor = MagicMock()
        executor.run.return_value = result
        return SecurityService(executor=executor)

    def test_get_defender_status(self) -> None:
        svc = self._make_svc(self._make_result(
            stdout='{"RealTimeProtectionEnabled":"True","AntivirusEnabled":"True"}'
        ))
        result = svc.get_defender_status()
        assert result["RealTimeProtectionEnabled"] == "True"

    def test_get_defender_status_empty(self) -> None:
        svc = self._make_svc(self._make_result(stdout="not json"))
        result = svc.get_defender_status()
        assert result == {}

    def test_list_firewall_rules(self) -> None:
        svc = self._make_svc(self._make_result(
            stdout='[{"Name":"Block Telnet","Direction":"Inbound","Action":"Block",'
            '"Enabled":"True","Profile":"Any","Program":"System"}]'
        ))
        result = svc.list_firewall_rules()
        assert len(result) == 1
        assert result[0].name == "Block Telnet"

    def test_list_firewall_rules_empty(self) -> None:
        svc = self._make_svc(self._make_result(stdout="[]"))
        result = svc.list_firewall_rules()
        assert len(result) == 0

    def test_enable_defender_realtime_success(self) -> None:
        svc = self._make_svc(self._make_result(exit_code=0))
        result = svc.enable_defender_realtime()
        assert result.succeeded

    def test_enable_defender_realtime_failure(self) -> None:
        svc = self._make_svc(self._make_result(exit_code=1))
        result = svc.enable_defender_realtime()
        assert result.failed

    def test_disable_defender_realtime_success(self) -> None:
        svc = self._make_svc(self._make_result(exit_code=0))
        result = svc.disable_defender_realtime()
        assert result.succeeded

    def test_disable_defender_realtime_failure(self) -> None:
        svc = self._make_svc(self._make_result(exit_code=1))
        result = svc.disable_defender_realtime()
        assert result.failed

    def test_parse_firewall_rules_single(self) -> None:
        stdout = '{"Name":"Rule1","Direction":"Inbound","Action":"Allow",'
        stdout += '"Enabled":"True","Profile":"Domain","Program":"any"}'
        result = SecurityService._parse_firewall_rules(stdout)
        assert len(result) == 1
        assert result[0].action == "Allow"
