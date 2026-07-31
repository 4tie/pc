"""Installed Software module — ViewModel for querying installed programs."""

from __future__ import annotations

from typing import Any

import structlog

from windows_control_center.core.operations.model import OperationResult
from windows_control_center.core.services.installed_software_service import InstalledSoftwareService
from windows_control_center.domain.models.system import InstalledSoftwareInfo

_log: Any = structlog.get_logger(__name__)


class InstalledSoftwareViewModel:
    def __init__(self, service: InstalledSoftwareService | None = None) -> None:
        self._service = service or InstalledSoftwareService()
        self._items: list[InstalledSoftwareInfo] = []
        self._filter_text: str = ""

    def load_software(self) -> list[InstalledSoftwareInfo]:
        self._service.invalidate_cache()
        self._items = self._service.list_installed()
        return self.get_filtered_software()

    def get_filtered_software(self) -> list[InstalledSoftwareInfo]:
        if not self._filter_text:
            return list(self._items)
        lower = self._filter_text.lower()
        return [
            s for s in self._items
            if lower in s.name.lower()
            or lower in s.publisher.lower()
            or lower in s.version.lower()
        ]

    def set_filter(self, text: str) -> list[InstalledSoftwareInfo]:
        self._filter_text = text
        return self.get_filtered_software()

    def uninstall(self, name: str) -> OperationResult:
        return self._service.uninstall(name)

    def uninstall_winget(self, package_id: str) -> OperationResult:
        """Uninstall a package using Winget."""
        return self._service.uninstall_winget(package_id)

    def upgrade_winget(self, package_id: str) -> OperationResult:
        """Upgrade a package using Winget."""
        return self._service.upgrade_winget(package_id)

    def upgrade_all_winget(self) -> OperationResult:
        """Upgrade all packages via Winget."""
        return self._service.upgrade_all_winget()

    def refresh(self) -> list[InstalledSoftwareInfo]:
        return self.load_software()
