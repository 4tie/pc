"""Unit tests for Drivers module ViewModel."""

from __future__ import annotations

from unittest.mock import MagicMock, patch

import pytest

from windows_control_center.core.errors.base import ElevationRequiredError
from windows_control_center.core.operations.model import OperationStatus
from windows_control_center.core.services.driver_service import DriverService
from windows_control_center.domain.models.system import DriverInfo
from windows_control_center.modules.drivers.viewmodel import DriverViewModel


@pytest.mark.unit
class TestDriverViewModel:
    def _make_driver(self, provider: str = "Intel", device_class: str = "Display") -> DriverInfo:
        return DriverInfo(
            provider=provider, date="2024-01-01", version="1.0",
            device_class=device_class, inf_name="oem0.inf", device_id="PCI\\VEN_8086",
        )

    @patch.object(DriverService, "list_drivers")
    def test_load_drivers(self, mock_list: MagicMock) -> None:
        mock_list.return_value = [self._make_driver("Intel"), self._make_driver("NVIDIA")]
        vm = DriverViewModel()
        result = vm.load_drivers()
        assert len(result) == 2

    def test_filter_by_provider(self) -> None:
        vm = DriverViewModel()
        vm._drivers = [self._make_driver("Intel"), self._make_driver("NVIDIA")]
        result = vm.set_filter("intel")
        assert len(result) == 1
        assert result[0].provider == "Intel"

    def test_filter_by_device_class(self) -> None:
        vm = DriverViewModel()
        vm._drivers = [
            self._make_driver("A", "Display"),
            self._make_driver("B", "Network"),
        ]
        result = vm.set_filter("network")
        assert len(result) == 1
        assert result[0].device_class == "Network"

    def test_empty_filter_returns_all(self) -> None:
        vm = DriverViewModel()
        vm._drivers = [self._make_driver("A"), self._make_driver("B")]
        result = vm.set_filter("")
        assert len(result) == 2

    @patch.object(DriverService, "export_drivers")
    def test_export_drivers(self, mock_export: MagicMock) -> None:
        mock_export.return_value = MagicMock(status=OperationStatus.SUCCEEDED, message="OK")
        vm = DriverViewModel()
        result = vm.export_drivers("C:\\Drivers")
        assert result.status == OperationStatus.SUCCEEDED

    @patch.object(DriverService, "list_drivers")
    def test_load_drivers_elevation_error(self, mock_list: MagicMock) -> None:
        mock_list.side_effect = ElevationRequiredError(
            title="Administrator Privileges Required",
            explanation="Querying device drivers requires administrator privileges.",
            suggested_action="Restart the application as administrator to view drivers.",
        )
        vm = DriverViewModel()
        with pytest.raises(ElevationRequiredError):
            vm.load_drivers()
