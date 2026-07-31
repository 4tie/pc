"""Installed software service — queries Windows registry for installed programs."""

from __future__ import annotations

import shlex
from typing import Any

import structlog

from windows_control_center.core.commands.executor import CommandExecutor
from windows_control_center.core.commands.powershell import PowerShellService
from windows_control_center.core.operations.model import OperationResult, OperationStatus
from windows_control_center.domain.models.system import InstalledSoftwareInfo

_log: Any = structlog.get_logger(__name__)

_UNINSTALL_KEY = r"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall"
_UNINSTALL_WOW64 = r"SOFTWARE\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall"
_WINGET_EXE = "winget.exe"


class InstalledSoftwareService:
    def __init__(self) -> None:
        self._cache: list[InstalledSoftwareInfo] | None = None
        self._executor = CommandExecutor()
        self._powershell = PowerShellService()

    def list_installed(self) -> list[InstalledSoftwareInfo]:
        if self._cache is not None:
            return list(self._cache)
        self._cache = self._read_all()
        return list(self._cache)

    def get_software(self, name: str) -> InstalledSoftwareInfo | None:
        items = self.list_installed()
        lower = name.lower()
        for item in items:
            if lower in item.name.lower():
                return item
        return None

    def invalidate_cache(self) -> None:
        self._cache = None

    def uninstall(self, name: str) -> OperationResult:
        software = self.get_software(name)
        if software is None:
            return OperationResult(
                operation_id="",
                operation_name="uninstall_software",
                status=OperationStatus.FAILED,
                message=f"Application '{name}' was not found.",
                error_title="Uninstall failed",
                error_explanation="The selected application could not be resolved.",
            )

        uninstall_string = software.uninstall_string.strip()
        if not uninstall_string:
            return OperationResult(
                operation_id="",
                operation_name="uninstall_software",
                status=OperationStatus.FAILED,
                message=f"No uninstall command available for '{software.name}'.",
                error_title="Uninstall unavailable",
                error_explanation="This application does not expose a valid uninstall command.",
            )

        try:
            args = shlex.split(uninstall_string, posix=False)
        except ValueError as exc:
            return OperationResult(
                operation_id="",
                operation_name="uninstall_software",
                status=OperationStatus.FAILED,
                message=f"Failed to parse uninstall command for '{software.name}'.",
                error_title="Uninstall failed",
                error_explanation=str(exc),
                technical_details=uninstall_string,
            )

        try:
            result = self._executor.run(args, timeout_s=300)
        except Exception as exc:  # noqa: BLE001
            return OperationResult(
                operation_id="",
                operation_name="uninstall_software",
                status=OperationStatus.FAILED,
                message=f"Failed to execute uninstall for '{software.name}'.",
                error_title="Uninstall execution failed",
                error_explanation=str(exc),
                technical_details=uninstall_string,
            )

        if result.exit_code == 0:
            self.invalidate_cache()
            return OperationResult(
                operation_id="",
                operation_name="uninstall_software",
                status=OperationStatus.SUCCEEDED,
                message=f"Successfully uninstalled '{software.name}'.",
                duration_ms=result.duration_ms,
            )

        return OperationResult(
            operation_id="",
            operation_name="uninstall_software",
            status=OperationStatus.FAILED,
            message=f"Failed to uninstall '{software.name}'.",
            error_title="Uninstall failed",
            error_explanation="The uninstall command returned a non-zero exit code.",
            technical_details=result.stderr or result.stdout,
            duration_ms=result.duration_ms,
        )

    def uninstall_winget(self, package_id: str) -> OperationResult:
        """Uninstall a package using Winget."""
        try:
            result = self._executor.run(
                [
                    _WINGET_EXE, "uninstall", "--id", package_id,
                    "--accept-source-agreements",
                ],
                timeout_s=300,
            )
        except Exception as exc:  # noqa: BLE001
            return OperationResult(
                operation_id="",
                operation_name="winget_uninstall",
                status=OperationStatus.FAILED,
                message=f"Failed to execute Winget uninstall for '{package_id}'.",
                error_title="Winget uninstall failed",
                error_explanation=str(exc),
            )

        if result.exit_code == 0:
            self.invalidate_cache()
            return OperationResult(
                operation_id="",
                operation_name="winget_uninstall",
                status=OperationStatus.SUCCEEDED,
                message=f"Successfully uninstalled '{package_id}' via Winget.",
                duration_ms=result.duration_ms,
            )

        return OperationResult(
            operation_id="",
            operation_name="winget_uninstall",
            status=OperationStatus.FAILED,
            message=f"Failed to uninstall '{package_id}' via Winget.",
            error_title="Winget uninstall failed",
            error_explanation="The Winget command returned a non-zero exit code.",
            technical_details=result.stderr or result.stdout,
            duration_ms=result.duration_ms,
        )

    def upgrade_winget(self, package_id: str) -> OperationResult:
        """Upgrade a package using Winget."""
        try:
            result = self._executor.run(
                [
                    _WINGET_EXE, "upgrade", "--id", package_id,
                    "--accept-package-agreements",
                    "--accept-source-agreements",
                ],
                timeout_s=300,
            )
        except Exception as exc:  # noqa: BLE001
            return OperationResult(
                operation_id="",
                operation_name="winget_upgrade",
                status=OperationStatus.FAILED,
                message=f"Failed to execute Winget upgrade for '{package_id}'.",
                error_title="Winget upgrade failed",
                error_explanation=str(exc),
            )

        if result.exit_code == 0:
            self.invalidate_cache()
            return OperationResult(
                operation_id="",
                operation_name="winget_upgrade",
                status=OperationStatus.SUCCEEDED,
                message=f"Successfully upgraded '{package_id}' via Winget.",
                duration_ms=result.duration_ms,
            )

        return OperationResult(
            operation_id="",
            operation_name="winget_upgrade",
            status=OperationStatus.FAILED,
            message=f"Failed to upgrade '{package_id}' via Winget.",
            error_title="Winget upgrade failed",
            error_explanation="The Winget command returned a non-zero exit code.",
            technical_details=result.stderr or result.stdout,
            duration_ms=result.duration_ms,
        )

    def upgrade_all_winget(self) -> OperationResult:
        """Upgrade all packages that have updates available via Winget."""
        try:
            result = self._executor.run(
                [
                    _WINGET_EXE, "upgrade", "--all",
                    "--accept-package-agreements",
                    "--accept-source-agreements",
                ],
                timeout_s=600,
            )
        except Exception as exc:  # noqa: BLE001
            return OperationResult(
                operation_id="",
                operation_name="winget_upgrade_all",
                status=OperationStatus.FAILED,
                message="Failed to execute Winget upgrade all.",
                error_title="Winget upgrade all failed",
                error_explanation=str(exc),
            )

        if result.exit_code == 0:
            self.invalidate_cache()
            return OperationResult(
                operation_id="",
                operation_name="winget_upgrade_all",
                status=OperationStatus.SUCCEEDED,
                message="Successfully upgraded all packages via Winget.",
                duration_ms=result.duration_ms,
            )

        return OperationResult(
            operation_id="",
            operation_name="winget_upgrade_all",
            status=OperationStatus.FAILED,
            message="Failed to upgrade all packages via Winget.",
            error_title="Winget upgrade all failed",
            error_explanation="The Winget command returned a non-zero exit code.",
            technical_details=result.stderr or result.stdout,
            duration_ms=result.duration_ms,
        )

    def _read_all(self) -> list[InstalledSoftwareInfo]:
        items: list[InstalledSoftwareInfo] = []
        try:
            items.extend(self._read_hive("HKLM", _UNINSTALL_KEY))
            items.extend(self._read_hive("HKLM", _UNINSTALL_WOW64))
            items.extend(self._read_hive("HKCU", _UNINSTALL_KEY))
        except Exception as exc:
            _log.error("installed_software_read_failed", error=str(exc))
        seen: set[str] = set()
        unique: list[InstalledSoftwareInfo] = []
        for item in items:
            if item.name not in seen:
                seen.add(item.name)
                unique.append(item)
        return unique

    def _read_hive(self, hive: str, subkey: str) -> list[InstalledSoftwareInfo]:
        try:
            import winreg
        except ImportError:
            return self._read_hive_fallback(hive, subkey)

        results: list[InstalledSoftwareInfo] = []
        hive_const = getattr(winreg, hive, None)
        if hive_const is None:
            return results

        view_flags = [0]
        if hasattr(winreg, "KEY_WOW64_64KEY") and hasattr(winreg, "KEY_WOW64_32KEY"):
            view_flags = [
                winreg.KEY_READ | winreg.KEY_WOW64_64KEY,
                winreg.KEY_READ | winreg.KEY_WOW64_32KEY,
            ]

        for access in view_flags:
            try:
                key = winreg.OpenKey(hive_const, subkey, 0, access)
            except OSError:
                continue
            try:
                i = 0
                while True:
                    try:
                        sub_name = winreg.EnumKey(key, i)
                        try:
                            sub_key = winreg.OpenKey(key, sub_name, 0, access)
                        except OSError:
                            i += 1
                            continue
                        try:
                            name = self._get_reg_value(sub_key, "DisplayName")
                            if not name:
                                i += 1
                                continue
                            results.append(
                                InstalledSoftwareInfo(
                                    name=name,
                                    version=self._get_reg_value(
                                        sub_key,
                                        "DisplayVersion",
                                        "",
                                    ),
                                    publisher=self._get_reg_value(
                                        sub_key,
                                        "Publisher",
                                        "",
                                    ),
                                    install_date=self._get_reg_value(
                                        sub_key,
                                        "InstallDate",
                                        "",
                                    ),
                                    uninstall_string=self._get_reg_value(
                                        sub_key,
                                        "UninstallString",
                                        "",
                                    ),
                                )
                            )
                        finally:
                            winreg.CloseKey(sub_key)
                        i += 1
                    except OSError:
                        break
            finally:
                winreg.CloseKey(key)
        return results

    def _read_hive_fallback(self, hive: str, subkey: str) -> list[InstalledSoftwareInfo]:
        _log.debug("winreg_unavailable", hive=hive, subkey=subkey)
        return []

    @staticmethod
    def _get_reg_value(key: Any, name: str, default: str = "") -> str:
        try:
            import winreg
            value, _ = winreg.QueryValueEx(key, name)
            return str(value) if value else default
        except (OSError, ImportError):
            return default
