"""Cleanup module — ViewModel for disk cleanup and system maintenance."""

from __future__ import annotations

from typing import Any

import structlog

from windows_control_center.core.operations.model import (
    OperationRequest,
    OperationResult,
    RiskLevel,
)
from windows_control_center.core.services.cleanup_service import CleanupService
from windows_control_center.domain.models.system import CleanupTarget

_log: Any = structlog.get_logger(__name__)


class CleanupViewModel:
    def __init__(self, service: CleanupService | None = None) -> None:
        self._service = service or CleanupService()
        self._targets: list[CleanupTarget] = []

    def scan_targets(self) -> list[CleanupTarget]:
        self._targets = self._service.scan_targets()
        return list(self._targets)

    def clean_target(self, target: CleanupTarget) -> OperationResult:
        request = OperationRequest(
            operation_name="cleanup_target",
            module_id="cleanup",
            risk_level=RiskLevel.MODERATE,
            description=f"Clean '{target.name}' ({target.path})",
            target=target.path,
        )
        _log.info("cleanup_target_requested", name=target.name, op_id=request.operation_id)
        return self._service.clean_target(target)

    def clean_selected(self) -> OperationResult:
        selected = [t for t in self._targets if t.selected]
        request = OperationRequest(
            operation_name="cleanup_all",
            module_id="cleanup",
            risk_level=RiskLevel.MODERATE,
            description=f"Clean {len(selected)} selected targets",
        )
        _log.info("cleanup_all_requested", count=len(selected), op_id=request.operation_id)
        return self._service.clean_all(selected)

    def toggle_target(self, index: int, selected: bool) -> None:
        if 0 <= index < len(self._targets):
            old = self._targets[index]
            self._targets[index] = CleanupTarget(
                name=old.name, path=old.path, size_bytes=old.size_bytes,
                category=old.category, selected=selected,
            )

    def refresh(self) -> list[CleanupTarget]:
        return self.scan_targets()
