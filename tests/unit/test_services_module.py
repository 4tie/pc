"""Unit tests for Services module."""

from __future__ import annotations

from unittest.mock import MagicMock, patch

import pytest

from windows_control_center.core.operations.model import OperationStatus
from windows_control_center.core.services.windows_service import WindowsServiceManager
from windows_control_center.domain.models.system import ServiceInfo
from windows_control_center.modules.services.viewmodel import ServicesViewModel


@pytest.mark.unit
class TestServicesViewModel:
    def _make_service(self, name: str, status: str = "RUNNING") -> ServiceInfo:
        return ServiceInfo(
            name=name,
            display_name=f"{name} Service",
            status=status,
            start_type="AUTO_START",
            pid=100,
            description="",
        )

    @patch.object(WindowsServiceManager, "list_services")
    def test_load_services(self, mock_list: MagicMock) -> None:
        mock_list.return_value = [
            self._make_service("Spooler"),
            self._make_service("WSearch", "STOPPED"),
        ]
        vm = ServicesViewModel()
        result = vm.load_services()
        assert len(result) == 2

    def test_filter_by_name(self) -> None:
        vm = ServicesViewModel()
        vm._services = [
            self._make_service("Spooler"),
            self._make_service("WSearch"),
        ]
        result = vm.set_filter("spool")
        assert len(result) == 1
        assert result[0].name == "Spooler"

    def test_filter_by_status(self) -> None:
        vm = ServicesViewModel()
        vm._services = [
            self._make_service("A", "RUNNING"),
            self._make_service("B", "STOPPED"),
        ]
        result = vm.set_filter("stopped")
        assert len(result) == 1
        assert result[0].name == "B"

    def test_empty_filter_returns_all(self) -> None:
        vm = ServicesViewModel()
        vm._services = [self._make_service("A"), self._make_service("B")]
        result = vm.set_filter("")
        assert len(result) == 2

    @patch.object(WindowsServiceManager, "start_service")
    def test_start_service(self, mock_start: MagicMock) -> None:
        mock_start.return_value = MagicMock(
            status=OperationStatus.SUCCEEDED, message="Started"
        )
        vm = ServicesViewModel()
        result = vm.start_service("Spooler")
        assert result.status == OperationStatus.SUCCEEDED

    @patch.object(WindowsServiceManager, "stop_service")
    def test_stop_service(self, mock_stop: MagicMock) -> None:
        mock_stop.return_value = MagicMock(
            status=OperationStatus.SUCCEEDED, message="Stopped"
        )
        vm = ServicesViewModel()
        result = vm.stop_service("Spooler")
        assert result.status == OperationStatus.SUCCEEDED
