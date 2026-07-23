"""Network service — queries adapters, flushes DNS, manages TCP/IP."""

from __future__ import annotations

import json
from typing import Any

import structlog

from windows_control_center.core.commands.executor import CommandExecutor
from windows_control_center.core.operations.model import (
    OperationResult,
    OperationStatus,
)
from windows_control_center.domain.models.system import NetworkAdapter

_log: Any = structlog.get_logger(__name__)

_DEFAULT_TIMEOUT_S = 30


class NetworkService:
    def __init__(self, executor: CommandExecutor | None = None) -> None:
        self._executor = executor or CommandExecutor()

    def list_adapters(self) -> list[NetworkAdapter]:
        result = self._executor.run(
            [
                "powershell.exe", "-NoProfile", "-NonInteractive", "-Command",
                "Get-NetAdapter | Select-Object Name, Status, "
                "IPAddress, MacAddress, DNSServer, LinkSpeed | ConvertTo-Json",
            ],
            timeout_s=_DEFAULT_TIMEOUT_S,
        )
        if result.exit_code != 0:
            _log.warning("network_adapter_list_failed", stderr=result.stderr)
            return []
        return self._parse_adapters(result.stdout)

    def flush_dns(self) -> OperationResult:
        _log.info("dns_flush_requested")
        result = self._executor.run(
            ["ipconfig", "/flushdns"],
            timeout_s=_DEFAULT_TIMEOUT_S,
        )
        if result.exit_code == 0:
            return OperationResult(
                operation_id="",
                operation_name="flush_dns",
                status=OperationStatus.SUCCEEDED,
                message="DNS cache flushed successfully",
                duration_ms=result.duration_ms,
            )
        return OperationResult(
            operation_id="",
            operation_name="flush_dns",
            status=OperationStatus.FAILED,
            message="Failed to flush DNS cache",
            technical_details=result.stderr,
            duration_ms=result.duration_ms,
        )

    def reset_tcp_ip(self) -> OperationResult:
        _log.info("tcp_ip_reset_requested")
        result = self._executor.run(
            ["netsh", "int", "ip", "reset"],
            timeout_s=120,
        )
        if result.exit_code == 0:
            return OperationResult(
                operation_id="",
                operation_name="reset_tcp_ip",
                status=OperationStatus.SUCCEEDED,
                message="TCP/IP reset successfully. A restart may be required.",
                duration_ms=result.duration_ms,
            )
        return OperationResult(
            operation_id="",
            operation_name="reset_tcp_ip",
            status=OperationStatus.FAILED,
            message="Failed to reset TCP/IP",
            technical_details=result.stderr,
            duration_ms=result.duration_ms,
        )

    def get_dns_servers(self) -> list[str]:
        result = self._executor.run(
            [
                "powershell.exe", "-NoProfile", "-NonInteractive", "-Command",
                "Get-DnsClientServerAddress | Select-Object ServerAddresses | "
                "ConvertTo-Json",
            ],
            timeout_s=_DEFAULT_TIMEOUT_S,
        )
        if result.exit_code != 0:
            return []
        try:
            data = json.loads(result.stdout)
        except (json.JSONDecodeError, TypeError):
            return []
        if isinstance(data, dict):
            data = [data]
        servers: list[str] = []
        for item in data:
            addrs = item.get("ServerAddresses", [])
            if isinstance(addrs, list):
                servers.extend(str(a) for a in addrs)
            elif addrs:
                servers.append(str(addrs))
        return servers

    @staticmethod
    def _parse_adapters(stdout: str) -> list[NetworkAdapter]:
        try:
            data = json.loads(stdout)
        except (json.JSONDecodeError, TypeError):
            return []
        if isinstance(data, dict):
            data = [data]
        adapters: list[NetworkAdapter] = []
        for item in data:
            ip_raw = item.get("IPAddress", "")
            ips = ", ".join(ip_raw) if isinstance(ip_raw, list) else str(ip_raw)
            dns_raw = item.get("DNSServer", "")
            dns = ", ".join(dns_raw) if isinstance(dns_raw, list) else str(dns_raw)
            adapters.append(NetworkAdapter(
                name=str(item.get("Name", "")),
                status=str(item.get("Status", "")),
                ip_address=ips,
                mac_address=str(item.get("MacAddress", "")),
                dns_servers=dns,
                speed=str(item.get("LinkSpeed", "")),
            ))
        return adapters
