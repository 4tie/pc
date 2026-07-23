"""Unit tests for Backup service."""

from __future__ import annotations

from unittest.mock import MagicMock

import pytest

from windows_control_center.core.services.backup_service import BackupService
from windows_control_center.domain.models.system import CommandResult


@pytest.mark.unit
class TestBackupService:
    def _make_result(self, stdout: str = "", exit_code: int = 0) -> CommandResult:
        return CommandResult(exit_code=exit_code, stdout=stdout, stderr="", duration_ms=100)

    def _make_svc(self, result: CommandResult) -> BackupService:
        executor = MagicMock()
        executor.run.return_value = result
        return BackupService(executor=executor)

    def test_list_restore_points(self) -> None:
        svc = self._make_svc(self._make_result(
            stdout='[{"SequenceNumber":1,"Description":"Test","CreationTime":"2024-01-01",'
            '"RestorePointType":" MODIFY_SETTINGS"}]'
        ))
        result = svc.list_restore_points()
        assert len(result) == 1
        assert result[0].sequence_number == 1

    def test_list_restore_points_empty(self) -> None:
        svc = self._make_svc(self._make_result(stdout="[]"))
        result = svc.list_restore_points()
        assert len(result) == 0

    def test_list_restore_points_invalid_json(self) -> None:
        svc = self._make_svc(self._make_result(stdout="not json"))
        result = svc.list_restore_points()
        assert len(result) == 0

    def test_create_restore_point_success(self) -> None:
        svc = self._make_svc(self._make_result(exit_code=0))
        result = svc.create_restore_point("Before Update")
        assert result.succeeded

    def test_create_restore_point_failure(self) -> None:
        svc = self._make_svc(self._make_result(exit_code=1))
        result = svc.create_restore_point("Failed Point")
        assert result.failed

    def test_restore_to_point_success(self) -> None:
        svc = self._make_svc(self._make_result(exit_code=0))
        result = svc.restore_to_point(1)
        assert result.succeeded

    def test_restore_to_point_failure(self) -> None:
        svc = self._make_svc(self._make_result(exit_code=1))
        result = svc.restore_to_point(999)
        assert result.failed

    def test_parse_restore_points_single(self) -> None:
        stdout = '{"SequenceNumber":5,"Description":"Test Point",'
        stdout += '"CreationTime":"2024-06-01","RestorePointType":"APPLICATION_INSTALL"}'
        result = BackupService._parse_restore_points(stdout)
        assert len(result) == 1
        assert result[0].description == "Test Point"
