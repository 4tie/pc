"""Unit tests for Startup module."""

from __future__ import annotations

from unittest.mock import MagicMock, patch

import pytest

from windows_control_center.core.operations.model import OperationStatus
from windows_control_center.core.services.startup_service import StartupService
from windows_control_center.domain.models.system import StartupItem
from windows_control_center.modules.startup.viewmodel import StartupViewModel


@pytest.mark.unit
class TestStartupViewModel:
    def _make_item(self, name: str, enabled: bool = True) -> StartupItem:
        return StartupItem(
            name=name,
            path=f"C:\\{name}.exe",
            location="HKCU",
            enabled=enabled,
            command=f"C:\\{name}.exe",
        )

    @patch.object(StartupService, "list_startup_items")
    def test_load_items(self, mock_list: MagicMock) -> None:
        mock_list.return_value = [
            self._make_item("App1"),
            self._make_item("App2", enabled=False),
        ]
        vm = StartupViewModel()
        result = vm.load_items()
        assert len(result) == 2

    def test_filter_by_name(self) -> None:
        vm = StartupViewModel()
        vm._items = [self._make_item("MyApp"), self._make_item("Other")]
        result = vm.set_filter("myapp")
        assert len(result) == 1
        assert result[0].name == "MyApp"

    def test_filter_by_location(self) -> None:
        vm = StartupViewModel()
        vm._items = [
            StartupItem("A", "a.exe", "HKCU", True, "a.exe"),
            StartupItem("B", "b.exe", "HKLM", True, "b.exe"),
        ]
        result = vm.set_filter("hklm")
        assert len(result) == 1
        assert result[0].name == "B"

    @patch.object(StartupService, "enable_startup_item")
    def test_enable_item(self, mock_enable: MagicMock) -> None:
        mock_enable.return_value = MagicMock(
            status=OperationStatus.SUCCEEDED, message="Enabled"
        )
        vm = StartupViewModel()
        result = vm.enable_item("MyApp")
        assert result.status == OperationStatus.SUCCEEDED

    @patch.object(StartupService, "disable_startup_item")
    def test_disable_item(self, mock_disable: MagicMock) -> None:
        mock_disable.return_value = MagicMock(
            status=OperationStatus.SUCCEEDED, message="Disabled"
        )
        vm = StartupViewModel()
        result = vm.disable_item("MyApp")
        assert result.status == OperationStatus.SUCCEEDED
