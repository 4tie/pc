"""Unit tests for Installed Software module ViewModel."""

from __future__ import annotations

from unittest.mock import MagicMock, patch

import pytest

from windows_control_center.core.services.installed_software_service import InstalledSoftwareService
from windows_control_center.domain.models.system import InstalledSoftwareInfo
from windows_control_center.modules.installed_software.viewmodel import InstalledSoftwareViewModel


@pytest.mark.unit
class TestInstalledSoftwareViewModel:
    def _make_software(self, name: str) -> InstalledSoftwareInfo:
        return InstalledSoftwareInfo(
            name=name, version="1.0", publisher="Publisher",
            install_date="20240101", uninstall_string="uninst.exe",
        )

    @patch.object(InstalledSoftwareService, "list_installed")
    def test_load_software(self, mock_list: MagicMock) -> None:
        mock_list.return_value = [self._make_software("Chrome"), self._make_software("Firefox")]
        vm = InstalledSoftwareViewModel()
        result = vm.load_software()
        assert len(result) == 2

    def test_filter_by_name(self) -> None:
        vm = InstalledSoftwareViewModel()
        vm._items = [self._make_software("Chrome"), self._make_software("Firefox")]
        result = vm.set_filter("chrome")
        assert len(result) == 1
        assert result[0].name == "Chrome"

    def test_filter_by_publisher(self) -> None:
        vm = InstalledSoftwareViewModel()
        vm._items = [
            InstalledSoftwareInfo("A", "1", "Google", "", ""),
            InstalledSoftwareInfo("B", "1", "Mozilla", "", ""),
        ]
        result = vm.set_filter("google")
        assert len(result) == 1
        assert result[0].name == "A"

    def test_empty_filter_returns_all(self) -> None:
        vm = InstalledSoftwareViewModel()
        vm._items = [self._make_software("A"), self._make_software("B")]
        result = vm.set_filter("")
        assert len(result) == 2

    @patch.object(InstalledSoftwareService, "invalidate_cache")
    @patch.object(InstalledSoftwareService, "list_installed")
    def test_refresh(self, mock_list: MagicMock, mock_invalidate: MagicMock) -> None:
        mock_list.return_value = [self._make_software("A")]
        vm = InstalledSoftwareViewModel()
        result = vm.refresh()
        assert len(result) == 1
        mock_invalidate.assert_called_once()
