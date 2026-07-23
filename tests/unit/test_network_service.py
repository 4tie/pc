"""Unit tests for Network service."""

from __future__ import annotations

from unittest.mock import MagicMock

import pytest

from windows_control_center.core.services.network_service import NetworkService
from windows_control_center.domain.models.system import CommandResult


@pytest.mark.unit
class TestNetworkService:
    def _make_result(self, stdout: str = "", exit_code: int = 0) -> CommandResult:
        return CommandResult(exit_code=exit_code, stdout=stdout, stderr="", duration_ms=100)

    def _make_svc(self, result: CommandResult) -> NetworkService:
        executor = MagicMock()
        executor.run.return_value = result
        return NetworkService(executor=executor)

    def test_list_adapters(self) -> None:
        svc = self._make_svc(self._make_result(
            stdout='[{"Name":"Ethernet","Status":"Up","IPAddress":["192.168.1.1"],'
            '"MacAddress":"AA:BB:CC:DD:EE:FF","DNSServer":["8.8.8.8"],'
            '"LinkSpeed":"1 Gbps"}]'
        ))
        result = svc.list_adapters()
        assert len(result) == 1
        assert result[0].name == "Ethernet"

    def test_list_adapters_empty(self) -> None:
        svc = self._make_svc(self._make_result(stdout="[]"))
        result = svc.list_adapters()
        assert len(result) == 0

    def test_list_adapters_invalid_json(self) -> None:
        svc = self._make_svc(self._make_result(stdout="not json"))
        result = svc.list_adapters()
        assert len(result) == 0

    def test_flush_dns_success(self) -> None:
        svc = self._make_svc(self._make_result(exit_code=0))
        result = svc.flush_dns()
        assert result.succeeded

    def test_flush_dns_failure(self) -> None:
        svc = self._make_svc(self._make_result(exit_code=1))
        result = svc.flush_dns()
        assert result.failed

    def test_reset_tcp_ip_success(self) -> None:
        svc = self._make_svc(self._make_result(exit_code=0))
        result = svc.reset_tcp_ip()
        assert result.succeeded

    def test_reset_tcp_ip_failure(self) -> None:
        svc = self._make_svc(self._make_result(exit_code=1))
        result = svc.reset_tcp_ip()
        assert result.failed

    def test_parse_adapters_single(self) -> None:
        stdout = '{"Name":"Wi-Fi","Status":"Up","IPAddress":"10.0.0.1",'
        stdout += '"MacAddress":"11:22:33:44:55:66","DNSServer":"1.1.1.1",'
        stdout += '"LinkSpeed":"866 Mbps"}'
        result = NetworkService._parse_adapters(stdout)
        assert len(result) == 1
        assert result[0].name == "Wi-Fi"
