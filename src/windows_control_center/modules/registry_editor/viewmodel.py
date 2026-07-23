"""Registry Editor module — ViewModel for browsing and editing registry."""

from __future__ import annotations

from typing import Any

import structlog

from windows_control_center.core.operations.model import (
    OperationRequest,
    OperationResult,
    RiskLevel,
)
from windows_control_center.core.services.registry_editor_service import RegistryEditorService
from windows_control_center.domain.models.system import RegistryValue

_log: Any = structlog.get_logger(__name__)


class RegistryEditorViewModel:
    def __init__(self, service: RegistryEditorService | None = None) -> None:
        self._service = service or RegistryEditorService()
        self._current_hive: str = "HKLM"
        self._current_path: str = ""
        self._keys: list[str] = []
        self._values: list[RegistryValue] = []

    @property
    def current_path(self) -> str:
        if self._current_path:
            return f"{self._current_hive}\\{self._current_path}"
        return self._current_hive

    def list_keys(self, hive: str | None = None, path: str | None = None) -> list[str]:
        h = hive or self._current_hive
        p = path if path is not None else self._current_path
        self._current_hive = h
        self._current_path = p
        self._keys = self._service.list_keys(h, p)
        return list(self._keys)

    def list_values(self, hive: str | None = None, path: str | None = None) -> list[RegistryValue]:
        h = hive or self._current_hive
        p = path if path is not None else self._current_path
        self._values = self._service.list_values(h, p)
        return list(self._values)

    def navigate_to(self, hive: str, path: str) -> tuple[list[str], list[RegistryValue]]:
        self._current_hive = hive
        self._current_path = path
        keys = self.list_keys(hive, path)
        values = self.list_values(hive, path)
        return keys, values

    def navigate_up(self) -> tuple[list[str], list[RegistryValue]]:
        if not self._current_path:
            return self.list_keys(), []
        parts = self._current_path.rstrip("\\").split("\\")
        parent = "\\".join(parts[:-1])
        return self.navigate_to(self._current_hive, parent)

    def read_value(self, name: str) -> RegistryValue:
        return self._service.read_value(self._current_hive, self._current_path, name)

    def write_value(
        self,
        name: str,
        value_type: str,
        data: str | int | bytes | list[str] | None,
    ) -> OperationResult:
        request = OperationRequest(
            operation_name="registry_write",
            module_id="registry_editor",
            risk_level=RiskLevel.HIGH,
            description=f"Write registry value '{name}'",
            target=f"{self._current_hive}\\{self._current_path}\\{name}",
        )
        _log.info(
            "registry_write_requested",
            name=name,
            op_id=request.operation_id,
        )
        return self._service.write_value(
            self._current_hive, self._current_path, name, value_type, data,
        )
