"""Backup module — ViewModel for restore point management."""

from __future__ import annotations

from typing import Any

import structlog

from windows_control_center.core.operations.model import (
    OperationRequest,
    OperationResult,
    RiskLevel,
)
from windows_control_center.core.services.backup_service import BackupService
from windows_control_center.domain.models.system import RestorePoint

_log: Any = structlog.get_logger(__name__)


class BackupViewModel:
    def __init__(self, service: BackupService | None = None) -> None:
        self._service = service or BackupService()
        self._points: list[RestorePoint] = []
        self._filter_text: str = ""

    def load_restore_points(self) -> list[RestorePoint]:
        self._points = self._service.list_restore_points()
        return self.get_filtered_points()

    def get_filtered_points(self) -> list[RestorePoint]:
        if not self._filter_text:
            return list(self._points)
        lower = self._filter_text.lower()
        return [
            p for p in self._points
            if lower in p.description.lower()
            or lower in str(p.sequence_number)
        ]

    def set_filter(self, text: str) -> list[RestorePoint]:
        self._filter_text = text
        return self.get_filtered_points()

    def create_restore_point(self, description: str) -> OperationResult:
        request = OperationRequest(
            operation_name="create_restore_point",
            module_id="backup",
            risk_level=RiskLevel.MODERATE,
            description=f"Create restore point '{description}'",
            target=description,
        )
        _log.info(
            "restore_point_create_requested",
            description=description,
            op_id=request.operation_id,
        )
        return self._service.create_restore_point(description)

    def restore_to_point(self, sequence_number: int) -> OperationResult:
        request = OperationRequest(
            operation_name="restore_to_point",
            module_id="backup",
            risk_level=RiskLevel.CRITICAL,
            description=f"Restore system to point {sequence_number}",
            target=str(sequence_number),
        )
        _log.info(
            "restore_to_point_requested",
            sequence=sequence_number,
            op_id=request.operation_id,
        )
        return self._service.restore_to_point(sequence_number)

    def refresh(self) -> list[RestorePoint]:
        return self.load_restore_points()
