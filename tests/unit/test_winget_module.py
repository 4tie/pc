"""Unit tests for Winget module ViewModel."""

from __future__ import annotations

from unittest.mock import MagicMock, patch

import pytest

from windows_control_center.core.operations.model import OperationStatus
from windows_control_center.core.services.winget_service import WingetService
from windows_control_center.domain.models.system import WingetPackage
from windows_control_center.modules.winget.viewmodel import WingetViewModel


@pytest.mark.unit
class TestWingetViewModel:
    def _make_package(self, name: str, id: str = "") -> WingetPackage:
        return WingetPackage(
            id=id or name.lower(), name=name,
            version="1.0", available_version="2.0", source="winget",
        )

    @patch.object(WingetService, "list_installed")
    def test_load_installed(self, mock_list: MagicMock) -> None:
        mock_list.return_value = [self._make_package("Chrome"), self._make_package("Firefox")]
        vm = WingetViewModel()
        result = vm.load_installed()
        assert len(result) == 2

    def test_filter_by_name(self) -> None:
        vm = WingetViewModel()
        vm._packages = [self._make_package("Chrome"), self._make_package("Firefox")]
        result = vm.set_filter("chrome")
        assert len(result) == 1
        assert result[0].name == "Chrome"

    def test_filter_by_id(self) -> None:
        vm = WingetViewModel()
        vm._packages = [
            WingetPackage("google.chrome", "Chrome", "1.0", "2.0", "winget"),
            WingetPackage("mozilla.firefox", "Firefox", "1.0", "2.0", "winget"),
        ]
        result = vm.set_filter("google")
        assert len(result) == 1
        assert result[0].id == "google.chrome"

    @patch.object(WingetService, "install")
    def test_install(self, mock_install: MagicMock) -> None:
        mock_install.return_value = MagicMock(status=OperationStatus.SUCCEEDED, message="OK")
        vm = WingetViewModel()
        result = vm.install("Google.Chrome")
        assert result.status == OperationStatus.SUCCEEDED

    @patch.object(WingetService, "uninstall")
    def test_uninstall(self, mock_uninstall: MagicMock) -> None:
        mock_uninstall.return_value = MagicMock(status=OperationStatus.SUCCEEDED, message="OK")
        vm = WingetViewModel()
        result = vm.uninstall("Google.Chrome")
        assert result.status == OperationStatus.SUCCEEDED

    @patch.object(WingetService, "upgrade")
    def test_upgrade(self, mock_upgrade: MagicMock) -> None:
        mock_upgrade.return_value = MagicMock(status=OperationStatus.SUCCEEDED, message="OK")
        vm = WingetViewModel()
        result = vm.upgrade("Google.Chrome")
        assert result.status == OperationStatus.SUCCEEDED
