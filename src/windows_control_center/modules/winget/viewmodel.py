"""Winget module — ViewModel for package installation via winget CLI."""

from __future__ import annotations

from typing import Any

import structlog

from windows_control_center.core.operations.model import (
    OperationRequest,
    OperationResult,
    RiskLevel,
)
from windows_control_center.core.services.winget_service import WingetService
from windows_control_center.domain.models.system import WingetPackage

_log: Any = structlog.get_logger(__name__)


class WingetViewModel:
    """ViewModel for installing packages via Winget."""

    def __init__(self, service: WingetService | None = None) -> None:
        self._service = service or WingetService()
        self._packages: list[WingetPackage] = []
        self._filter_text: str = ""

    def search(self, query: str) -> list[WingetPackage]:
        """Search for available packages."""
        self._packages = self._service.search(query)
        self._filter_text = ""
        return list(self._packages)

    def get_filtered_packages(self) -> list[WingetPackage]:
        """Get packages filtered by current filter text."""
        if not self._filter_text:
            return list(self._packages)
        lower = self._filter_text.lower()
        return [
            p for p in self._packages
            if lower in p.name.lower()
            or lower in p.id.lower()
            or lower in p.source.lower()
        ]

    def set_filter(self, text: str) -> list[WingetPackage]:
        """Set filter text and return filtered packages."""
        self._filter_text = text
        return self.get_filtered_packages()

    def install(self, package_id: str) -> OperationResult:
        """Install a package by ID."""
        request = OperationRequest(
            operation_name="winget_install",
            module_id="winget",
            risk_level=RiskLevel.MODERATE,
            description=f"Install package '{package_id}' via Winget",
            target=package_id,
        )
        _log.info("winget_install_requested", package_id=package_id, op_id=request.operation_id)
        return self._service.install(package_id)
