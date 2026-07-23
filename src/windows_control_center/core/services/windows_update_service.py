"""Windows Update service — queries and installs Windows updates."""

from __future__ import annotations

from typing import Any

import structlog

from windows_control_center.core.commands.executor import CommandExecutor
from windows_control_center.core.operations.model import (
    OperationResult,
    OperationStatus,
)
from windows_control_center.domain.models.system import WindowsUpdate

_log: Any = structlog.get_logger(__name__)

_DEFAULT_TIMEOUT_S = 60


class WindowsUpdateService:
    def __init__(self, executor: CommandExecutor | None = None) -> None:
        self._executor = executor or CommandExecutor()

    def list_updates(self) -> list[WindowsUpdate]:
        result = self._executor.run(
            [
                "powershell.exe", "-NoProfile", "-NonInteractive", "-Command",
                "Get-HotFix | Select-Object HotFixID, Description, InstalledOn, "
                "InstalledBy | ConvertTo-Json",
            ],
            timeout_s=_DEFAULT_TIMEOUT_S,
        )
        if result.exit_code != 0:
            _log.warning("windows_update_list_failed", stderr=result.stderr)
            return []
        return self._parse_hotfix_output(result.stdout)

    def check_for_updates(self) -> list[WindowsUpdate]:
        self._executor.run(
            [
                "powershell.exe", "-NoProfile", "-NonInteractive", "-Command",
                "(New-Object -ComObject Microsoft.Update.Session).CreateUpdateSearcher()"
                ".Search(\"IsInstalled=0\").Updates | Select-Object Title, "
                "KBArticleIDs | ConvertTo-Json",
            ],
            timeout_s=120,
        )
        return self.list_updates()

    def install_update(self, kb_article: str) -> OperationResult:
        _log.info("windows_update_install_requested", kb=kb_article)
        result = self._executor.run(
            [
                "powershell.exe", "-NoProfile", "-NonInteractive", "-Command",
                f"$session = New-Object -ComObject Microsoft.Update.Session; "
                f"$searcher = $session.CreateUpdateSearcher(); "
                f"$updates = $searcher.Search('IsInstalled=0'); "
                f"$toInstall = $session.CreateUpdateColl(); "
                f"foreach($u in $updates.Updates) {{ "
                f"  if($u.KBArticleIDs -contains '{kb_article}') {{ "
                f"    $toInstall.Add($u) }} }}; "
                f"$installer = $session.CreateUpdateInstaller(); "
                f"$result = $installer.Install($toInstall); "
                f"$result.ResultCode",
            ],
            timeout_s=600,
        )
        if result.exit_code == 0:
            return OperationResult(
                operation_id="",
                operation_name="install_windows_update",
                status=OperationStatus.SUCCEEDED,
                message=f"Update {kb_article} installed successfully",
                duration_ms=result.duration_ms,
            )
        return OperationResult(
            operation_id="",
            operation_name="install_windows_update",
            status=OperationStatus.FAILED,
            message=f"Failed to install update {kb_article}",
            technical_details=result.stderr,
            duration_ms=result.duration_ms,
        )

    @staticmethod
    def _parse_hotfix_output(stdout: str) -> list[WindowsUpdate]:
        import json

        updates: list[WindowsUpdate] = []
        try:
            data = json.loads(stdout)
        except (json.JSONDecodeError, TypeError):
            return updates
        if isinstance(data, dict):
            data = [data]
        for item in data:
            updates.append(WindowsUpdate(
                kb_article=str(item.get("HotFixID", "")),
                title=str(item.get("Description", "")),
                description="",
                severity="",
                status="Installed",
                download_size=str(item.get("InstalledOn", "")),
            ))
        return updates
