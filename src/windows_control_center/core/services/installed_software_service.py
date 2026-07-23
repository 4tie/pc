"""Installed software service — queries Windows registry for installed programs."""

from __future__ import annotations

from typing import Any

import structlog

from windows_control_center.domain.models.system import InstalledSoftwareInfo

_log: Any = structlog.get_logger(__name__)

_UNINSTALL_KEY = r"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall"
_UNINSTALL_WOW64 = r"SOFTWARE\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall"


class InstalledSoftwareService:
    def __init__(self) -> None:
        self._cache: list[InstalledSoftwareInfo] | None = None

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
        try:
            key = winreg.OpenKey(hive_const, subkey)
        except OSError:
            return results
        try:
            i = 0
            while True:
                try:
                    sub_name = winreg.EnumKey(key, i)
                    sub_key = winreg.OpenKey(key, sub_name)
                    try:
                        name = self._get_reg_value(sub_key, "DisplayName")
                        if not name:
                            i += 1
                            continue
                        results.append(InstalledSoftwareInfo(
                            name=name,
                            version=self._get_reg_value(sub_key, "DisplayVersion", ""),
                            publisher=self._get_reg_value(sub_key, "Publisher", ""),
                            install_date=self._get_reg_value(sub_key, "InstallDate", ""),
                            uninstall_string=self._get_reg_value(sub_key, "UninstallString", ""),
                        ))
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
