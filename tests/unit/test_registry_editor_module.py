"""Unit tests for Registry Editor module ViewModel."""

from __future__ import annotations

from unittest.mock import MagicMock, patch

import pytest

from windows_control_center.core.services.registry_editor_service import RegistryEditorService
from windows_control_center.domain.models.system import RegistryValue
from windows_control_center.modules.registry_editor.viewmodel import RegistryEditorViewModel


@pytest.mark.unit
class TestRegistryEditorViewModel:
    def test_initial_path(self) -> None:
        vm = RegistryEditorViewModel()
        assert vm.current_path == "HKLM"

    @patch.object(RegistryEditorService, "list_keys")
    def test_list_keys(self, mock_keys: MagicMock) -> None:
        mock_keys.return_value = ["SOFTWARE", "SYSTEM"]
        vm = RegistryEditorViewModel()
        result = vm.list_keys("HKLM", "")
        assert len(result) == 2

    @patch.object(RegistryEditorService, "list_values")
    def test_list_values(self, mock_values: MagicMock) -> None:
        mock_values.return_value = [
            RegistryValue("Path", "REG_SZ", "C:\\Windows"),
        ]
        vm = RegistryEditorViewModel()
        result = vm.list_values("HKLM", "SYSTEM\\CurrentControlSet")
        assert len(result) == 1
        assert result[0].name == "Path"

    @patch.object(RegistryEditorService, "list_keys")
    @patch.object(RegistryEditorService, "list_values")
    def test_navigate_to(self, mock_values: MagicMock, mock_keys: MagicMock) -> None:
        mock_keys.return_value = ["SubKey"]
        mock_values.return_value = []
        vm = RegistryEditorViewModel()
        keys, values = vm.navigate_to("HKLM", "SOFTWARE")
        assert len(keys) == 1
        assert vm._current_hive == "HKLM"
        assert vm._current_path == "SOFTWARE"

    @patch.object(RegistryEditorService, "list_keys")
    @patch.object(RegistryEditorService, "list_values")
    def test_navigate_up(self, mock_values: MagicMock, mock_keys: MagicMock) -> None:
        mock_keys.return_value = ["Parent"]
        mock_values.return_value = []
        vm = RegistryEditorViewModel()
        vm._current_hive = "HKLM"
        vm._current_path = "SOFTWARE\\Microsoft"
        vm.navigate_up()
        assert vm._current_path == "SOFTWARE"

    @patch.object(RegistryEditorService, "read_value")
    def test_read_value(self, mock_read: MagicMock) -> None:
        mock_read.return_value = RegistryValue("Test", "REG_SZ", "value")
        vm = RegistryEditorViewModel()
        result = vm.read_value("Test")
        assert result.name == "Test"
