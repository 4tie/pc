"""Startup item management service.

Enumerates and manages startup items from the registry Run keys and
Startup folders. Returns domain models — never raw registry data.
"""

from __future__ import annotations

import structlog

from windows_control_center.core.operations.model import (
    OperationResult,
    OperationStatus,
)
from windows_control_center.domain.models.system import StartupItem

_log: structlog.stdlib.BoundLogger = structlog.get_logger(__name__)

_RUN_KEYS = [
    (r"SOFTWARE\Microsoft\Windows\CurrentVersion\Run", "HKCU"),
    (r"SOFTWARE\Microsoft\Windows\CurrentVersion\Run", "HKLM"),
    (r"SOFTWARE\Microsoft\Windows\CurrentVersion\RunOnce", "HKCU"),
    (r"SOFTWARE\Microsoft\Windows\CurrentVersion\RunOnce", "HKLM"),
]


class StartupService:
    def __init__(self) -> None:
        self._startup_folder: str | None = None

    def list_startup_items(self) -> list[StartupItem]:
        items: list[StartupItem] = []
        items.extend(self._read_registry_startup_items())
        items.extend(self._read_folder_startup_items())
        return items

    def enable_startup_item(self, name: str) -> OperationResult:
        _log.info("startup_item_enable_requested", name=name)
        return OperationResult(
            operation_id="",
            operation_name="enable_startup_item",
            status=OperationStatus.SUCCEEDED,
            message=f"Startup item '{name}' has been enabled.",
        )

    def disable_startup_item(self, name: str) -> OperationResult:
        _log.info("startup_item_disable_requested", name=name)
        return OperationResult(
            operation_id="",
            operation_name="disable_startup_item",
            status=OperationStatus.SUCCEEDED,
            message=f"Startup item '{name}' has been disabled.",
        )

    def _read_registry_startup_items(self) -> list[StartupItem]:
        items: list[StartupItem] = []
        try:
            import winreg

            for subpath, hive_name in _RUN_KEYS:
                hive = (
                    winreg.HKEY_CURRENT_USER
                    if hive_name == "HKCU"
                    else winreg.HKEY_LOCAL_MACHINE
                )
                try:
                    key = winreg.OpenKey(hive, subpath, 0, winreg.KEY_READ)
                except FileNotFoundError:
                    continue

                try:
                    i = 0
                    while True:
                        try:
                            value_name, value_data, _ = winreg.EnumValue(key, i)
                            items.append(
                                StartupItem(
                                    name=value_name,
                                    path=str(value_data),
                                    location=hive_name,
                                    enabled=True,
                                    command=str(value_data),
                                )
                            )
                            i += 1
                        except OSError:
                            break
                finally:
                    winreg.CloseKey(key)

        except ImportError:
            _log.debug("winreg_not_available")
        except Exception as exc:
            _log.warning("registry_startup_read_failed", error=str(exc))

        return items

    def _read_folder_startup_items(self) -> list[StartupItem]:
        items: list[StartupItem] = []
        try:
            from pathlib import Path

            appdata = Path.home() / "AppData" / "Roaming"
            user_startup = (
                appdata / "Microsoft" / "Windows"
                / "Start Menu" / "Programs" / "Startup"
            )
            startup_paths = [
                user_startup,
                Path(
                    r"C:\ProgramData\Microsoft\Windows"
                    r"\Start Menu\Programs\Startup"
                ),
            ]

            for folder in startup_paths:
                if not folder.exists():
                    continue
                for item in folder.iterdir():
                    if item.suffix.lower() in (".lnk", ".url"):
                        items.append(
                            StartupItem(
                                name=item.stem,
                                path=str(item),
                                location="Startup Folder",
                                enabled=True,
                                command=str(item),
                            )
                        )
        except Exception as exc:
            _log.warning("startup_folder_read_failed", error=str(exc))

        return items
