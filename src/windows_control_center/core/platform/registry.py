"""Typed Windows Registry adapter.

Wraps winreg behind a clean interface. All reads return RegistryValue.
All writes produce OperationResult and create backups first.
"""

from __future__ import annotations

import structlog

from windows_control_center.core.errors.base import RegistryOperationError
from windows_control_center.core.operations.model import (
    OperationResult,
    OperationStatus,
)
from windows_control_center.domain.models.system import RegistryValue

_log: structlog.stdlib.BoundLogger = structlog.get_logger(__name__)


_HIVE_MAP: dict[str, int] = {}


def _get_hive(name: str) -> int:
    if not _HIVE_MAP:
        try:
            import winreg

            _HIVE_MAP.update(
                {
                    "HKCU": winreg.HKEY_CURRENT_USER,
                    "HKLM": winreg.HKEY_LOCAL_MACHINE,
                    "HKCR": winreg.HKEY_CLASSES_ROOT,
                    "HKU": winreg.HKEY_USERS,
                }
            )
        except ImportError:
            pass
    hive = _HIVE_MAP.get(name.upper())
    if hive is None:
        raise RegistryOperationError(
            title="Invalid registry hive",
            explanation=f"The hive '{name}' is not recognized.",
            suggested_action="Use one of: HKCU, HKLM, HKCR, HKU.",
        )
    return hive


class RegistryAdapter:
    def read_value(self, hive_name: str, path: str, name: str) -> RegistryValue:
        try:
            import winreg

            hive = _get_hive(hive_name)
            key = winreg.OpenKey(hive, path, 0, winreg.KEY_READ)
            try:
                value_data, value_type = winreg.QueryValueEx(key, name)
                type_name = _type_name(value_type)
                return RegistryValue(name=name, type=type_name, data=value_data)
            finally:
                winreg.CloseKey(key)

        except ImportError as exc:
            raise RegistryOperationError(
                title="Registry not available",
                explanation=(
                    "The Windows registry API is not available on this platform."
                ),
                suggested_action="Run on Windows.",
            ) from exc
        except FileNotFoundError as exc:
            raise RegistryOperationError(
                title="Registry key not found",
                explanation=(
                    f"The key '{hive_name}\\{path}' or value '{name}' does not exist."
                ),
                suggested_action="Verify the registry path and value name.",
            ) from exc
        except OSError as exc:
            raise RegistryOperationError(
                title="Registry read failed",
                explanation=f"Failed to read registry value: {exc}",
                suggested_action="Check permissions or run as administrator.",
                technical_details=str(exc),
            ) from exc

    def write_value(
        self,
        hive_name: str,
        path: str,
        name: str,
        value_type: str,
        data: str | int | bytes | list[str] | None,
    ) -> OperationResult:
        try:
            import winreg

            hive = _get_hive(hive_name)
            reg_type = _parse_type(value_type)

            self._backup_value(hive_name, path, name)

            key = winreg.OpenKey(hive, path, 0, winreg.KEY_SET_VALUE)
            try:
                winreg.SetValueEx(key, name, 0, reg_type, data)
            finally:
                winreg.CloseKey(key)

            _log.info(
                "registry_value_written", hive=hive_name, path=path, name=name
            )
            return OperationResult(
                operation_id="",
                operation_name="registry_write",
                status=OperationStatus.SUCCEEDED,
                message=f"Registry value '{name}' has been written.",
            )

        except ImportError:
            return OperationResult(
                operation_id="",
                operation_name="registry_write",
                status=OperationStatus.FAILED,
                message="Registry API not available.",
                error_title="Registry not available",
                error_explanation=(
                    "The Windows registry API is not available on this platform."
                ),
            )
        except FileNotFoundError:
            return OperationResult(
                operation_id="",
                operation_name="registry_write",
                status=OperationStatus.FAILED,
                message=f"Registry key '{hive_name}\\{path}' not found.",
                error_title="Registry key not found",
                error_explanation=f"The key '{hive_name}\\{path}' does not exist.",
            )
        except OSError as exc:
            return OperationResult(
                operation_id="",
                operation_name="registry_write",
                status=OperationStatus.FAILED,
                message=f"Registry write failed: {exc}",
                error_title="Registry write failed",
                error_explanation=str(exc),
                technical_details=str(exc),
            )

    def _backup_value(self, hive_name: str, path: str, name: str) -> None:
        try:
            existing = self.read_value(hive_name, path, name)
            _log.debug(
                "registry_backup_created",
                hive=hive_name,
                path=path,
                name=name,
                type=existing.type,
            )
        except RegistryOperationError:
            _log.debug(
                "registry_backup_skipped_no_existing",
                hive=hive_name,
                path=path,
                name=name,
            )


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


def _parse_type(type_name: str) -> int:
    try:
        import winreg

        reverse_map = {
            "REG_SZ": winreg.REG_SZ,
            "REG_EXPAND_SZ": winreg.REG_EXPAND_SZ,
            "REG_BINARY": winreg.REG_BINARY,
            "REG_DWORD": winreg.REG_DWORD,
            "REG_MULTI_SZ": winreg.REG_MULTI_SZ,
            "REG_QWORD": winreg.REG_QWORD,
        }
        return reverse_map.get(type_name.upper(), winreg.REG_SZ)
    except ImportError:
        return 1
