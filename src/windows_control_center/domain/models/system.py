"""Domain models for Windows system entities."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class ProcessInfo:
    pid: int
    name: str
    cpu_percent: float
    memory_mb: float
    status: str
    username: str
    create_time: float
    command_line: str


@dataclass(frozen=True)
class ServiceInfo:
    name: str
    display_name: str
    status: str
    start_type: str
    pid: int | None
    description: str


@dataclass(frozen=True)
class StartupItem:
    name: str
    path: str
    location: str
    enabled: bool
    command: str


@dataclass(frozen=True)
class RegistryValue:
    name: str
    type: str
    data: object


@dataclass(frozen=True)
class CommandResult:
    exit_code: int
    stdout: str
    stderr: str
    duration_ms: int
    timed_out: bool = False


@dataclass(frozen=True)
class InstalledSoftwareInfo:
    name: str
    version: str
    publisher: str
    install_date: str
    uninstall_string: str


@dataclass(frozen=True)
class WingetPackage:
    id: str
    name: str
    version: str
    available_version: str
    source: str


@dataclass(frozen=True)
class WindowsUpdate:
    kb_article: str
    title: str
    description: str
    severity: str
    status: str
    download_size: str


@dataclass(frozen=True)
class DriverInfo:
    provider: str
    date: str
    version: str
    device_class: str
    inf_name: str
    device_id: str


@dataclass(frozen=True)
class NetworkAdapter:
    name: str
    status: str
    ip_address: str
    mac_address: str
    dns_servers: str
    speed: str


@dataclass(frozen=True)
class FirewallRule:
    name: str
    direction: str
    action: str
    enabled: bool
    profile: str
    program: str


@dataclass(frozen=True)
class RestorePoint:
    sequence_number: int
    description: str
    creation_time: str
    restore_type: str


@dataclass(frozen=True)
class CleanupTarget:
    name: str
    path: str
    size_bytes: int
    category: str
    selected: bool


@dataclass(frozen=True)
class SystemTweak:
    id: str
    name: str
    description: str
    category: str
    current_value: str
    recommended_value: str
    risk_level: str


@dataclass(frozen=True)
class ChatMessage:
    role: str
    content: str
    timestamp: str


@dataclass(frozen=True)
class OllamaModel:
    name: str
    size: int
    modified_at: str
    family: str
    parameter_size: str
    quantization: str
