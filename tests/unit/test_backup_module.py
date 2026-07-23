"""Unit tests for Backup module ViewModel."""

from __future__ import annotations

from unittest.mock import MagicMock, patch

import pytest

from windows_control_center.core.operations.model import OperationStatus
from windows_control_center.core.services.backup_service import BackupService
from windows_control_center.domain.models.system import RestorePoint
from windows_control_center.modules.backup.viewmodel import BackupViewModel


@pytest.mark.unit
class TestBackupViewModel:
    def _make_point(self, seq: int = 1, desc: str = "Test") -> RestorePoint:
        return RestorePoint(
            sequence_number=seq, description=desc,
            creation_time="2024-01-01", restore_type="MODIFY_SETTINGS",
        )

    @patch.object(BackupService, "list_restore_points")
    def test_load_restore_points(self, mock_list: MagicMock) -> None:
        mock_list.return_value = [self._make_point(1, "A"), self._make_point(2, "B")]
        vm = BackupViewModel()
        result = vm.load_restore_points()
        assert len(result) == 2

    def test_filter_by_description(self) -> None:
        vm = BackupViewModel()
        vm._points = [self._make_point(1, "Before Update"), self._make_point(2, "Clean Install")]
        result = vm.set_filter("update")
        assert len(result) == 1
        assert result[0].description == "Before Update"

    def test_filter_by_sequence(self) -> None:
        vm = BackupViewModel()
        vm._points = [self._make_point(1, "A"), self._make_point(42, "B")]
        result = vm.set_filter("42")
        assert len(result) == 1
        assert result[0].sequence_number == 42

    @patch.object(BackupService, "create_restore_point")
    def test_create_restore_point(self, mock_create: MagicMock) -> None:
        mock_create.return_value = MagicMock(
            status=OperationStatus.SUCCEEDED, message="OK"
        )
        vm = BackupViewModel()
        result = vm.create_restore_point("Before Update")
        assert result.status == OperationStatus.SUCCEEDED

    @patch.object(BackupService, "restore_to_point")
    def test_restore_to_point(self, mock_restore: MagicMock) -> None:
        mock_restore.return_value = MagicMock(
            status=OperationStatus.SUCCEEDED, message="OK"
        )
        vm = BackupViewModel()
        result = vm.restore_to_point(1)
        assert result.status == OperationStatus.SUCCEEDED
