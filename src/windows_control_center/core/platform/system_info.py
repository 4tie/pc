"""System information provider.

Gathers real CPU, memory, disk, network, and OS data using psutil.
All functions return plain dataclasses; no UI dependency.
"""

from __future__ import annotations

import socket
import time
from dataclasses import dataclass, field

import psutil


@dataclass(frozen=True)
class CpuInfo:
    percent: float
    core_count: int
    logical_count: int
    frequency_mhz: float | None


@dataclass(frozen=True)
class MemoryInfo:
    total_gb: float
    used_gb: float
    available_gb: float
    percent: float


@dataclass(frozen=True)
class DiskInfo:
    path: str
    total_gb: float
    used_gb: float
    free_gb: float
    percent: float


@dataclass(frozen=True)
class NetworkInfo:
    bytes_sent: int
    bytes_recv: int
    connections: int
    hostname: str


@dataclass(frozen=True)
class SystemSnapshot:
    cpu: CpuInfo
    memory: MemoryInfo
    disks: list[DiskInfo]
    network: NetworkInfo
    timestamp: float = field(default_factory=time.time)


def get_cpu_info() -> CpuInfo:
    percent = psutil.cpu_percent(interval=0.1)
    counts = psutil.cpu_count(logical=False) or 0
    logical = psutil.cpu_count(logical=True) or 0
    freq = psutil.cpu_freq()
    return CpuInfo(
        percent=percent,
        core_count=counts,
        logical_count=logical,
        frequency_mhz=freq.current if freq else None,
    )


def get_memory_info() -> MemoryInfo:
    mem = psutil.virtual_memory()
    return MemoryInfo(
        total_gb=round(mem.total / (1024**3), 1),
        used_gb=round(mem.used / (1024**3), 1),
        available_gb=round(mem.available / (1024**3), 1),
        percent=mem.percent,
    )


def get_disk_info(path: str | None = None) -> list[DiskInfo]:
    partitions = psutil.disk_partitions(all=False)
    disks: list[DiskInfo] = []
    for p in partitions:
        if path and not p.mountpoint.startswith(path):
            continue
        try:
            usage = psutil.disk_usage(p.mountpoint)
            disks.append(
                DiskInfo(
                    path=p.mountpoint,
                    total_gb=round(usage.total / (1024**3), 1),
                    used_gb=round(usage.used / (1024**3), 1),
                    free_gb=round(usage.free / (1024**3), 1),
                    percent=usage.percent,
                )
            )
        except PermissionError:
            continue
    return disks


def get_network_info() -> NetworkInfo:
    counters = psutil.net_io_counters()
    conns = psutil.net_connections(kind="inet")
    try:
        hostname = socket.gethostname()
    except OSError:
        hostname = "Unknown"
    return NetworkInfo(
        bytes_sent=counters.bytes_sent,
        bytes_recv=counters.bytes_recv,
        connections=len(conns),
        hostname=hostname,
    )


def get_snapshot() -> SystemSnapshot:
    return SystemSnapshot(
        cpu=get_cpu_info(),
        memory=get_memory_info(),
        disks=get_disk_info(),
        network=get_network_info(),
    )


def format_bytes(n: int) -> str:
    if n >= 1_073_741_824:
        return f"{n / 1_073_741_824:.1f} GB"
    if n >= 1_048_576:
        return f"{n / 1_048_576:.1f} MB"
    if n >= 1024:
        return f"{n / 1024:.1f} KB"
    return f"{n} B"


def color_for_percent(pct: float) -> tuple[int, int, int]:
    if pct >= 90:
        return (220, 38, 38)
    if pct >= 70:
        return (202, 135, 0)
    return (16, 124, 16)
