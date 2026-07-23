"""Backup service — manages system restore points and registry backups."""

from __future__ import annotations

import json
from typing import Any

import structlog

from windows_control_center.core.commands.executor import CommandExecutor
from windows_control_center.core.operations.model import (
    OperationResult,
    OperationStatus,
)
from windows_control_center.domain.models.system import RestorePoint

_log: Any = structlog.get_logger(__name__)

_DEFAULT_TIMEOUT_S = 60


class BackupService:
    def __init__(self, executor: CommandExecutor | None = None) -> None:
        self._executor = executor or CommandExecutor()

    def list_restore_points(self) -> list[RestorePoint]:
        result = self._executor.run(
            [
                "powershell.exe", "-NoProfile", "-NonInteractive", "-Command",
                "Get-ComputerRestorePoint | Select-Object SequenceNumber, "
                "Description, CreationTime, RestorePointType | ConvertTo-Json",
            ],
            timeout_s=_DEFAULT_TIMEOUT_S,
        )
        if result.exit_code != 0:
            _log.warning("restore_point_list_failed", stderr=result.stderr)
            return []
        return self._parse_restore_points(result.stdout)

    def create_restore_point(self, description: str) -> OperationResult:
        _log.info("restore_point_create_requested", description=description)
        result = self._executor.run(
            [
                "powershell.exe", "-NoProfile", "-NonInteractive", "-Command",
                f"Checkpoint-Computer -Description '{description}' "
                "-RestorePointType MODIFY_SETTINGS",
            ],
            timeout_s=300,
        )
        if result.exit_code == 0:
            return OperationResult(
                operation_id="",
                operation_name="create_restore_point",
                status=OperationStatus.SUCCEEDED,
                message=f"Restore point '{description}' created successfully",
                duration_ms=result.duration_ms,
            )
        return OperationResult(
            operation_id="",
            operation_name="create_restore_point",
            status=OperationStatus.FAILED,
            message=f"Failed to create restore point: {description}",
            technical_details=result.stderr,
            duration_ms=result.duration_ms,
        )

    def restore_to_point(self, sequence_number: int) -> OperationResult:
        _log.info("restore_to_point_requested", sequence=sequence_number)
        result = self._executor.run(
            [
                "powershell.exe", "-NoProfile", "-NonInteractive", "-Command",
                f"Restore-Computer -RestorePoint {sequence_number} -Confirm:$false",
            ],
            timeout_s=300,
        )
        if result.exit_code == 0:
            return OperationResult(
                operation_id="",
                operation_name="restore_to_point",
                status=OperationStatus.SUCCEEDED,
                message=f"System restored to point {sequence_number}. Restart required.",
                duration_ms=result.duration_ms,
            )
        return OperationResult(
            operation_id="",
            operation_name="restore_to_point",
            status=OperationStatus.FAILED,
            message=f"Failed to restore to point {sequence_number}",
            technical_details=result.stderr,
            duration_ms=result.duration_ms,
        )

    @staticmethod
    def _parse_restore_points(stdout: str) -> list[RestorePoint]:
        try:
            data = json.loads(stdout)
        except (json.JSONDecodeError, TypeError):
            return []
        if isinstance(data, dict):
            data = [data]
        points: list[RestorePoint] = []
        for item in data:
            points.append(RestorePoint(
                sequence_number=int(item.get("SequenceNumber", 0)),
                description=str(item.get("Description", "")),
                creation_time=str(item.get("CreationTime", "")),
                restore_type=str(item.get("RestorePointType", "")),
            ))
        return points
