"""Windows Update module — ViewModel for querying and installing updates."""

from __future__ import annotations

from typing import Any

import structlog

from windows_control_center.core.operations.model import (
    OperationRequest,
    OperationResult,
    RiskLevel,
)
from windows_control_center.core.services.windows_update_service import WindowsUpdateService
from windows_control_center.domain.models.system import WindowsUpdate

_log: Any = structlog.get_logger(__name__)


class WindowsUpdateViewModel:
    def __init__(self, service: WindowsUpdateService | None = None) -> None:
        self._service = service or WindowsUpdateService()
        self._updates: list[WindowsUpdate] = []
        self._filter_text: str = ""

    def load_updates(self) -> list[WindowsUpdate]:
        self._updates = self._service.list_updates()
        return self.get_filtered_updates()

    def check_for_updates(self) -> list[WindowsUpdate]:
        self._updates = self._service.check_for_updates()
        return self.get_filtered_updates()

    def get_filtered_updates(self) -> list[WindowsUpdate]:
        if not self._filter_text:
            return list(self._updates)
        lower = self._filter_text.lower()
        return [
            u for u in self._updates
            if lower in u.kb_article.lower()
            or lower in u.title.lower()
            or lower in u.severity.lower()
        ]

    def set_filter(self, text: str) -> list[WindowsUpdate]:
        self._filter_text = text
        return self.get_filtered_updates()

    def install_update(self, kb_article: str) -> OperationResult:
        request = OperationRequest(
            operation_name="install_windows_update",
            module_id="windows_update",
            risk_level=RiskLevel.HIGH,
            description=f"Install Windows update '{kb_article}'",
            target=kb_article,
        )
        _log.info(
            "windows_update_install_requested",
            kb=kb_article,
            op_id=request.operation_id,
        )
        return self._service.install_update(kb_article)

    def refresh(self) -> list[WindowsUpdate]:
        return self.load_updates()
