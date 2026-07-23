"""Unit tests for startup service."""

from __future__ import annotations

from unittest.mock import MagicMock, patch

import pytest

from windows_control_center.core.services.startup_service import StartupService
from windows_control_center.core.operations.model import OperationStatus


@pytest.mark.unit
class TestStartupService:
    def test_list_startup_items(self) -> None:
        svc = StartupService()
        with patch.object(svc, "_read_registry_startup_items", return_value=[]):
            with patch.object(svc, "_read_folder_startup_items", return_value=[]):
                result = svc.list_startup_items()
                assert result == []

    def test_enable_startup_item(self) -> None:
        svc = StartupService()
        result = svc.enable_startup_item("MyApp")
        assert result.status == OperationStatus.SUCCEEDED
        assert "MyApp" in result.message

    def test_disable_startup_item(self) -> None:
        svc = StartupService()
        result = svc.disable_startup_item("MyApp")
        assert result.status == OperationStatus.SUCCEEDED
        assert "MyApp" in result.message

    def test_list_combines_registry_and_folder(self) -> None:
        from windows_control_center.domain.models.system import StartupItem

        registry_item = StartupItem(
            name="RegApp", path="reg.exe", location="HKCU",
            enabled=True, command="reg.exe",
        )
        folder_item = StartupItem(
            name="FolderApp", path="folder.lnk",
            location="Startup Folder", enabled=True,
            command="folder.lnk",
        )

        svc = StartupService()
        with patch.object(
            svc, "_read_registry_startup_items", return_value=[registry_item]
        ):
            with patch.object(
                svc, "_read_folder_startup_items", return_value=[folder_item]
            ):
                result = svc.list_startup_items()
                assert len(result) == 2
                assert result[0].name == "RegApp"
                assert result[1].name == "FolderApp"
