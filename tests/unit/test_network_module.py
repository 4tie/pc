"""Unit tests for Network module ViewModel."""

from __future__ import annotations

from unittest.mock import MagicMock, patch

import pytest

from windows_control_center.core.operations.model import OperationStatus
from windows_control_center.core.services.network_service import NetworkService
from windows_control_center.domain.models.system import NetworkAdapter
from windows_control_center.modules.network.viewmodel import NetworkViewModel


@pytest.mark.unit
class TestNetworkViewModel:
    def _make_adapter(self, name: str = "Ethernet", status: str = "Up") -> NetworkAdapter:
        return NetworkAdapter(
            name=name, status=status, ip_address="192.168.1.1",
            mac_address="AA:BB:CC:DD:EE:FF", dns_servers="8.8.8.8", speed="1 Gbps",
        )

    @patch.object(NetworkService, "list_adapters")
    def test_load_adapters(self, mock_list: MagicMock) -> None:
        mock_list.return_value = [self._make_adapter("Ethernet"), self._make_adapter("Wi-Fi")]
        vm = NetworkViewModel()
        result = vm.load_adapters()
        assert len(result) == 2

    def test_filter_by_name(self) -> None:
        vm = NetworkViewModel()
        vm._adapters = [self._make_adapter("Ethernet"), self._make_adapter("Wi-Fi")]
        result = vm.set_filter("ethernet")
        assert len(result) == 1
        assert result[0].name == "Ethernet"

    def test_filter_by_status(self) -> None:
        vm = NetworkViewModel()
        vm._adapters = [
            self._make_adapter("A", "Up"),
            self._make_adapter("B", "Down"),
        ]
        result = vm.set_filter("down")
        assert len(result) == 1
        assert result[0].name == "B"

    def test_empty_filter_returns_all(self) -> None:
        vm = NetworkViewModel()
        vm._adapters = [self._make_adapter("A"), self._make_adapter("B")]
        result = vm.set_filter("")
        assert len(result) == 2

    @patch.object(NetworkService, "flush_dns")
    def test_flush_dns(self, mock_flush: MagicMock) -> None:
        mock_flush.return_value = MagicMock(
            status=OperationStatus.SUCCEEDED, message="OK"
        )
        vm = NetworkViewModel()
        result = vm.flush_dns()
        assert result.status == OperationStatus.SUCCEEDED

    @patch.object(NetworkService, "reset_tcp_ip")
    def test_reset_tcp_ip(self, mock_reset: MagicMock) -> None:
        mock_reset.return_value = MagicMock(
            status=OperationStatus.SUCCEEDED, message="OK"
        )
        vm = NetworkViewModel()
        result = vm.reset_tcp_ip()
        assert result.status == OperationStatus.SUCCEEDED
