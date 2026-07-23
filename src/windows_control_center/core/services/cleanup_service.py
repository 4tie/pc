"""Cleanup service — manages disk cleanup, temp files, and system maintenance."""

from __future__ import annotations

import os
import shutil
from typing import Any

import structlog

from windows_control_center.core.commands.executor import CommandExecutor
from windows_control_center.core.operations.model import (
    OperationResult,
    OperationStatus,
)
from windows_control_center.domain.models.system import CleanupTarget

_log: Any = structlog.get_logger(__name__)

_DEFAULT_TIMEOUT_S = 60


class CleanupService:
    def __init__(self, executor: CommandExecutor | None = None) -> None:
        self._executor = executor or CommandExecutor()

    def scan_targets(self) -> list[CleanupTarget]:
        targets: list[CleanupTarget] = []
        targets.extend(self._scan_temp_files())
        targets.extend(self._scan_windows_temp())
        targets.extend(self._scan_prefetch())
        targets.extend(self._scan_recycle_bin())
        return targets

    def clean_target(self, target: CleanupTarget) -> OperationResult:
        _log.info("cleanup_target_requested", name=target.name, path=target.path)
        if target.category == "prefetch":
            return self._clean_directory(target)
        if target.category == "recycle_bin":
            return self._empty_recycle_bin()
        return self._clean_directory(target)

    def clean_all(self, targets: list[CleanupTarget]) -> OperationResult:
        total_cleaned = 0
        failed = 0
        for target in targets:
            if not target.selected:
                continue
            result = self.clean_target(target)
            if result.succeeded:
                total_cleaned += 1
            else:
                failed += 1
        return OperationResult(
            operation_id="",
            operation_name="cleanup_all",
            status=OperationStatus.SUCCEEDED if failed == 0 else OperationStatus.FAILED,
            message=f"Cleaned {total_cleaned} targets, {failed} failed",
        )

    def _scan_temp_files(self) -> list[CleanupTarget]:
        temp_dir = os.environ.get("TEMP", "")
        if not temp_dir or not os.path.isdir(temp_dir):
            return []
        size = self._dir_size(temp_dir)
        return [CleanupTarget(
            name="User Temp Files",
            path=temp_dir,
            size_bytes=size,
            category="temp",
            selected=size > 0,
        )]

    def _scan_windows_temp(self) -> list[CleanupTarget]:
        win_temp = os.path.join(os.environ.get("SYSTEMROOT", "C:\\Windows"), "Temp")
        if not os.path.isdir(win_temp):
            return []
        size = self._dir_size(win_temp)
        return [CleanupTarget(
            name="Windows Temp Files",
            path=win_temp,
            size_bytes=size,
            category="temp",
            selected=size > 0,
        )]

    def _scan_prefetch(self) -> list[CleanupTarget]:
        prefetch = os.path.join(
            os.environ.get("SYSTEMROOT", "C:\\Windows"), "Prefetch",
        )
        if not os.path.isdir(prefetch):
            return []
        size = self._dir_size(prefetch)
        return [CleanupTarget(
            name="Prefetch Cache",
            path=prefetch,
            size_bytes=size,
            category="prefetch",
            selected=size > 0,
        )]

    def _scan_recycle_bin(self) -> list[CleanupTarget]:
        return [CleanupTarget(
            name="Recycle Bin",
            path="Recycle Bin",
            size_bytes=0,
            category="recycle_bin",
            selected=False,
        )]

    def _clean_directory(self, target: CleanupTarget) -> OperationResult:
        try:
            if os.path.isfile(target.path):
                os.remove(target.path)
                return OperationResult(
                    operation_id="",
                    operation_name="cleanup_directory",
                    status=OperationStatus.SUCCEEDED,
                    message=f"Removed file {target.name}",
                )
            count = 0
            for item in os.listdir(target.path):
                try:
                    item_path = os.path.join(target.path, item)
                    if os.path.isfile(item_path):
                        os.remove(item_path)
                        count += 1
                    elif os.path.isdir(item_path):
                        shutil.rmtree(item_path, ignore_errors=True)
                        count += 1
                except OSError:
                    pass
            return OperationResult(
                operation_id="",
                operation_name="cleanup_directory",
                status=OperationStatus.SUCCEEDED,
                message=f"Cleaned {count} items from {target.name}",
            )
        except Exception as exc:
            return OperationResult(
                operation_id="",
                operation_name="cleanup_directory",
                status=OperationStatus.FAILED,
                message=f"Failed to clean {target.name}: {exc}",
            )

    def _empty_recycle_bin(self) -> OperationResult:
        result = self._executor.run(
            ["powershell.exe", "-NoProfile", "-NonInteractive", "-Command",
             "Clear-RecycleBin -Force -ErrorAction SilentlyContinue"],
            timeout_s=_DEFAULT_TIMEOUT_S,
        )
        if result.exit_code == 0:
            return OperationResult(
                operation_id="",
                operation_name="empty_recycle_bin",
                status=OperationStatus.SUCCEEDED,
                message="Recycle Bin emptied",
            )
        return OperationResult(
            operation_id="",
            operation_name="empty_recycle_bin",
            status=OperationStatus.FAILED,
            message="Failed to empty Recycle Bin",
            technical_details=result.stderr,
        )

    @staticmethod
    def _dir_size(path: str) -> int:
        import contextlib
        total = 0
        try:
            for dirpath, _dirnames, filenames in os.walk(path):
                for f in filenames:
                    with contextlib.suppress(OSError):
                        total += os.path.getsize(os.path.join(dirpath, f))
        except OSError:
            pass
        return total
