"""Unit tests for Windows Update module ViewModel."""

from __future__ import annotations

from unittest.mock import MagicMock, patch

import pytest

from windows_control_center.core.operations.model import OperationStatus
from windows_control_center.core.services.windows_update_service import WindowsUpdateService
from windows_control_center.domain.models.system import WindowsUpdate
from windows_control_center.modules.windows_update.viewmodel import WindowsUpdateViewModel


@pytest.mark.unit
class TestWindowsUpdateViewModel:
    def _make_update(self, kb: str, title: str = "Update") -> WindowsUpdate:
        return WindowsUpdate(
            kb_article=kb, title=title, description="",
            severity="Important", status="Installed", download_size="10MB",
        )

    @patch.object(WindowsUpdateService, "list_updates")
    def test_load_updates(self, mock_list: MagicMock) -> None:
        mock_list.return_value = [self._make_update("KB123"), self._make_update("KB456")]
        vm = WindowsUpdateViewModel()
        result = vm.load_updates()
        assert len(result) == 2

    def test_filter_by_kb(self) -> None:
        vm = WindowsUpdateViewModel()
        vm._updates = [self._make_update("KB123"), self._make_update("KB456")]
        result = vm.set_filter("KB123")
        assert len(result) == 1
        assert result[0].kb_article == "KB123"

    def test_filter_by_title(self) -> None:
        vm = WindowsUpdateViewModel()
        vm._updates = [
            self._make_update("KB1", "Security Update"),
            self._make_update("KB2", "Feature Update"),
        ]
        result = vm.set_filter("security")
        assert len(result) == 1
        assert result[0].title == "Security Update"

    @patch.object(WindowsUpdateService, "install_update")
    def test_install_update(self, mock_install: MagicMock) -> None:
        mock_install.return_value = MagicMock(status=OperationStatus.SUCCEEDED, message="OK")
        vm = WindowsUpdateViewModel()
        result = vm.install_update("KB123")
        assert result.status == OperationStatus.SUCCEEDED

    @patch.object(WindowsUpdateService, "check_for_updates")
    def test_check_for_updates(self, mock_check: MagicMock) -> None:
        mock_check.return_value = [self._make_update("KB789")]
        vm = WindowsUpdateViewModel()
        result = vm.check_for_updates()
        assert len(result) == 1
