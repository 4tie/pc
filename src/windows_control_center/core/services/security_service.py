"""Security service — queries Windows Defender status and firewall rules."""

from __future__ import annotations

import json
from typing import Any

import structlog

from windows_control_center.core.commands.executor import CommandExecutor
from windows_control_center.core.operations.model import (
    OperationResult,
    OperationStatus,
)
from windows_control_center.domain.models.system import FirewallRule

_log: Any = structlog.get_logger(__name__)

_DEFAULT_TIMEOUT_S = 30


class SecurityService:
    def __init__(self, executor: CommandExecutor | None = None) -> None:
        self._executor = executor or CommandExecutor()

    def get_defender_status(self) -> dict[str, str]:
        result = self._executor.run(
            [
                "powershell.exe", "-NoProfile", "-NonInteractive", "-Command",
                "Get-MpComputerStatus | Select-Object RealTimeProtectionEnabled, "
                "AntivirusEnabled, AntispywareEnabled, "
                "AntivirusSignatureLastUpdated | ConvertTo-Json",
            ],
            timeout_s=_DEFAULT_TIMEOUT_S,
        )
        if result.exit_code != 0:
            _log.warning("defender_status_failed", stderr=result.stderr)
            return {}
        try:
            data = json.loads(result.stdout)
        except (json.JSONDecodeError, TypeError):
            return {}
        return {k: str(v) for k, v in data.items()} if isinstance(data, dict) else {}

    def list_firewall_rules(self) -> list[FirewallRule]:
        result = self._executor.run(
            [
                "powershell.exe", "-NoProfile", "-NonInteractive", "-Command",
                "Get-NetFirewallRule | Select-Object Name, Direction, Action, "
                "Enabled, Profile, Program | ConvertTo-Json",
            ],
            timeout_s=60,
        )
        if result.exit_code != 0:
            _log.warning("firewall_rules_list_failed", stderr=result.stderr)
            return []
        return self._parse_firewall_rules(result.stdout)

    def enable_defender_realtime(self) -> OperationResult:
        _log.info("defender_realtime_enable_requested")
        result = self._executor.run(
            [
                "powershell.exe", "-NoProfile", "-NonInteractive", "-Command",
                "Set-MpPreference -DisableRealtimeMonitoring $false",
            ],
            timeout_s=_DEFAULT_TIMEOUT_S,
        )
        if result.exit_code == 0:
            return OperationResult(
                operation_id="",
                operation_name="enable_defender_realtime",
                status=OperationStatus.SUCCEEDED,
                message="Real-time protection enabled",
                duration_ms=result.duration_ms,
            )
        return OperationResult(
            operation_id="",
            operation_name="enable_defender_realtime",
            status=OperationStatus.FAILED,
            message="Failed to enable real-time protection",
            technical_details=result.stderr,
            duration_ms=result.duration_ms,
        )

    def disable_defender_realtime(self) -> OperationResult:
        _log.info("defender_realtime_disable_requested")
        result = self._executor.run(
            [
                "powershell.exe", "-NoProfile", "-NonInteractive", "-Command",
                "Set-MpPreference -DisableRealtimeMonitoring $true",
            ],
            timeout_s=_DEFAULT_TIMEOUT_S,
        )
        if result.exit_code == 0:
            return OperationResult(
                operation_id="",
                operation_name="disable_defender_realtime",
                status=OperationStatus.SUCCEEDED,
                message="Real-time protection disabled",
                duration_ms=result.duration_ms,
            )
        return OperationResult(
            operation_id="",
            operation_name="disable_defender_realtime",
            status=OperationStatus.FAILED,
            message="Failed to disable real-time protection",
            technical_details=result.stderr,
            duration_ms=result.duration_ms,
        )

    @staticmethod
    def _parse_firewall_rules(stdout: str) -> list[FirewallRule]:
        try:
            data = json.loads(stdout)
        except (json.JSONDecodeError, TypeError):
            return []
        if isinstance(data, dict):
            data = [data]
        rules: list[FirewallRule] = []
        for item in data:
            rules.append(FirewallRule(
                name=str(item.get("Name", "")),
                direction=str(item.get("Direction", "")),
                action=str(item.get("Action", "")),
                enabled=str(item.get("Enabled", "")).lower() == "true",
                profile=str(item.get("Profile", "")),
                program=str(item.get("Program", "")),
            ))
        return rules
