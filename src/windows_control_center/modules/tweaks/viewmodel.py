"""Tweaks module — ViewModel for system tweaks and optimizations."""

from __future__ import annotations

from typing import Any

import structlog

from windows_control_center.core.operations.model import (
    OperationRequest,
    OperationResult,
    RiskLevel,
)
from windows_control_center.core.services.tweak_service import TweakService
from windows_control_center.domain.models.system import SystemTweak

_log: Any = structlog.get_logger(__name__)


class TweakViewModel:
    def __init__(self, service: TweakService | None = None) -> None:
        self._service = service or TweakService()
        self._tweaks: list[SystemTweak] = []
        self._filter_text: str = ""

    def load_tweaks(self) -> list[SystemTweak]:
        self._tweaks = self._service.list_tweaks()
        return self.get_filtered_tweaks()

    def get_filtered_tweaks(self) -> list[SystemTweak]:
        if not self._filter_text:
            return list(self._tweaks)
        lower = self._filter_text.lower()
        return [
            t for t in self._tweaks
            if lower in t.name.lower()
            or lower in t.category.lower()
            or lower in t.description.lower()
        ]

    def set_filter(self, text: str) -> list[SystemTweak]:
        self._filter_text = text
        return self.get_filtered_tweaks()

    def apply_tweak(self, tweak: SystemTweak) -> OperationResult:
        risk = RiskLevel.LOW
        if tweak.risk_level == "moderate":
            risk = RiskLevel.MODERATE
        elif tweak.risk_level == "high":
            risk = RiskLevel.HIGH
        request = OperationRequest(
            operation_name="apply_tweak",
            module_id="tweaks",
            risk_level=risk,
            description=f"Apply tweak: {tweak.name}",
            target=tweak.id,
        )
        _log.info("tweak_apply_requested", tweak_id=tweak.id, op_id=request.operation_id)
        return self._service.apply_tweak(tweak)

    def refresh(self) -> list[SystemTweak]:
        return self.load_tweaks()
