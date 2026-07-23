"""Registry Editor service — browse, read, write registry keys and values."""

from __future__ import annotations

from typing import Any

import structlog

from windows_control_center.core.operations.model import (
    OperationRequest,
    OperationResult,
    RiskLevel,
)
from windows_control_center.core.platform.registry import RegistryAdapter
from windows_control_center.domain.models.system import RegistryValue

_log: Any = structlog.get_logger(__name__)


class RegistryEditorService:
    def __init__(self, adapter: RegistryAdapter | None = None) -> None:
        self._adapter = adapter or RegistryAdapter()

    def list_keys(self, hive: str, path: str) -> list[str]:
        try:
            import winreg

            hive_const = self._get_hive(hive)
            key = winreg.OpenKey(hive_const, path, 0, winreg.KEY_READ)
            try:
                keys: list[str] = []
                i = 0
                while True:
                    try:
                        keys.append(winreg.EnumKey(key, i))
                        i += 1
                    except OSError:
                        break
                return keys
            finally:
                winreg.CloseKey(key)
        except (ImportError, OSError):
            return []

    def list_values(self, hive: str, path: str) -> list[RegistryValue]:
        try:
            import winreg

            hive_const = self._get_hive(hive)
            key = winreg.OpenKey(hive_const, path, 0, winreg.KEY_READ)
            try:
                values: list[RegistryValue] = []
                i = 0
                while True:
                    try:
                        name, data, type_code = winreg.EnumValue(key, i)
                        type_name = self._type_name(type_code)
                        values.append(RegistryValue(
                            name=name, type=type_name, data=data,
                        ))
                        i += 1
                    except OSError:
                        break
                return values
            finally:
                winreg.CloseKey(key)
        except (ImportError, OSError):
            return []

    def read_value(self, hive: str, path: str, name: str) -> RegistryValue:
        return self._adapter.read_value(hive, path, name)

    def write_value(
        self,
        hive: str,
        path: str,
        name: str,
        value_type: str,
        data: str | int | bytes | list[str] | None,
    ) -> OperationResult:
        request = OperationRequest(
            operation_name="registry_write",
            module_id="registry_editor",
            risk_level=RiskLevel.HIGH,
            description=f"Write registry value '{name}' in {hive}\\{path}",
            target=f"{hive}\\{path}\\{name}",
        )
        _log.info(
            "registry_write_requested",
            hive=hive,
            path=path,
            name=name,
            op_id=request.operation_id,
        )
        return self._adapter.write_value(hive, path, name, value_type, data)

    @staticmethod
    def _get_hive(hive: str) -> Any:
        try:
            import winreg

            hive_map = {
                "HKCU": winreg.HKEY_CURRENT_USER,
                "HKLM": winreg.HKEY_LOCAL_MACHINE,
                "HKCR": winreg.HKEY_CLASSES_ROOT,
                "HKU": winreg.HKEY_USERS,
            }
            return hive_map[hive.upper()]
        except (ImportError, KeyError):
            return None

    @staticmethod
    def _type_name(type_code: int) -> str:
        try:
            import winreg

            type_map = {
                winreg.REG_SZ: "REG_SZ",
                winreg.REG_EXPAND_SZ: "REG_EXPAND_SZ",
                winreg.REG_BINARY: "REG_BINARY",
                winreg.REG_DWORD: "REG_DWORD",
                winreg.REG_MULTI_SZ: "REG_MULTI_SZ",
                winreg.REG_QWORD: "REG_QWORD",
            }
            return type_map.get(type_code, f"REG_UNKNOWN({type_code})")
        except ImportError:
            return f"TYPE_{type_code}"
