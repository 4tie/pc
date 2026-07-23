"""Winget module — ViewModel for package management via winget CLI."""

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
    def __init__(self, service: WingetService | None = None) -> None:
        self._service = service or WingetService()
        self._packages: list[WingetPackage] = []
        self._filter_text: str = ""

    def load_installed(self) -> list[WingetPackage]:
        self._packages = self._service.list_installed()
        return self.get_filtered_packages()

    def search(self, query: str) -> list[WingetPackage]:
        self._packages = self._service.search(query)
        self._filter_text = ""
        return list(self._packages)

    def get_filtered_packages(self) -> list[WingetPackage]:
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
        self._filter_text = text
        return self.get_filtered_packages()

    def install(self, package_id: str) -> OperationResult:
        request = OperationRequest(
            operation_name="winget_install",
            module_id="winget",
            risk_level=RiskLevel.MODERATE,
            description=f"Install package '{package_id}' via Winget",
            target=package_id,
        )
        _log.info("winget_install_requested", package_id=package_id, op_id=request.operation_id)
        return self._service.install(package_id)

    def uninstall(self, package_id: str) -> OperationResult:
        request = OperationRequest(
            operation_name="winget_uninstall",
            module_id="winget",
            risk_level=RiskLevel.MODERATE,
            description=f"Uninstall package '{package_id}' via Winget",
            target=package_id,
        )
        _log.info("winget_uninstall_requested", package_id=package_id, op_id=request.operation_id)
        return self._service.uninstall(package_id)

    def upgrade(self, package_id: str) -> OperationResult:
        request = OperationRequest(
            operation_name="winget_upgrade",
            module_id="winget",
            risk_level=RiskLevel.LOW,
            description=f"Upgrade package '{package_id}' via Winget",
            target=package_id,
        )
        _log.info("winget_upgrade_requested", package_id=package_id, op_id=request.operation_id)
        return self._service.upgrade(package_id)

    def refresh(self) -> list[WingetPackage]:
        return self.load_installed()
