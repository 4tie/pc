"""Unit tests for the system information provider."""

from __future__ import annotations

from unittest.mock import MagicMock, patch

import pytest

from windows_control_center.core.platform.system_info import (
    CpuInfo,
    DiskInfo,
    MemoryInfo,
    NetworkInfo,
    SystemSnapshot,
    color_for_percent,
    format_bytes,
    get_cpu_info,
    get_disk_info,
    get_memory_info,
    get_network_info,
    get_snapshot,
)


@pytest.mark.unit
class TestCpuInfo:
    def test_dataclass_fields(self) -> None:
        cpu = CpuInfo(percent=50.0, core_count=4, logical_count=8, frequency_mhz=3500.0)
        assert cpu.percent == 50.0
        assert cpu.core_count == 4
        assert cpu.logical_count == 8
        assert cpu.frequency_mhz == 3500.0

    def test_frozen(self) -> None:
        cpu = CpuInfo(percent=50.0, core_count=4, logical_count=8, frequency_mhz=None)
        with pytest.raises(AttributeError):
            cpu.percent = 60.0  # type: ignore[misc]


@pytest.mark.unit
class TestMemoryInfo:
    def test_dataclass_fields(self) -> None:
        mem = MemoryInfo(total_gb=16.0, used_gb=8.0, available_gb=8.0, percent=50.0)
        assert mem.total_gb == 16.0
        assert mem.used_gb == 8.0
        assert mem.available_gb == 8.0
        assert mem.percent == 50.0

    def test_frozen(self) -> None:
        mem = MemoryInfo(total_gb=16.0, used_gb=8.0, available_gb=8.0, percent=50.0)
        with pytest.raises(AttributeError):
            mem.percent = 60.0  # type: ignore[misc]


@pytest.mark.unit
class TestDiskInfo:
    def test_dataclass_fields(self) -> None:
        d = DiskInfo(path="C:\\", total_gb=500.0, used_gb=250.0, free_gb=250.0, percent=50.0)
        assert d.path == "C:\\"
        assert d.total_gb == 500.0


@pytest.mark.unit
class TestNetworkInfo:
    def test_dataclass_fields(self) -> None:
        net = NetworkInfo(bytes_sent=1000, bytes_recv=2000, connections=5, hostname="test")
        assert net.bytes_sent == 1000
        assert net.hostname == "test"


@pytest.mark.unit
class TestSystemSnapshot:
    def test_dataclass_fields(self) -> None:
        cpu = CpuInfo(percent=0.0, core_count=0, logical_count=0, frequency_mhz=None)
        mem = MemoryInfo(total_gb=0.0, used_gb=0.0, available_gb=0.0, percent=0.0)
        net = NetworkInfo(bytes_sent=0, bytes_recv=0, connections=0, hostname="")
        snap = SystemSnapshot(cpu=cpu, memory=mem, disks=[], network=net)
        assert snap.cpu is cpu
        assert snap.memory is mem
        assert snap.disks == []
        assert snap.network is net
        assert snap.timestamp > 0


@pytest.mark.unit
class TestFormatBytes:
    def test_bytes(self) -> None:
        assert format_bytes(500) == "500 B"

    def test_kilobytes(self) -> None:
        assert format_bytes(2048) == "2.0 KB"

    def test_megabytes(self) -> None:
        assert format_bytes(2_097_152) == "2.0 MB"

    def test_gigabytes(self) -> None:
        assert format_bytes(1_073_741_824) == "1.0 GB"

    def test_zero(self) -> None:
        assert format_bytes(0) == "0 B"


@pytest.mark.unit
class TestColorForPercent:
    def test_green_below_70(self) -> None:
        r, g, b = color_for_percent(50.0)
        assert (r, g, b) == (16, 124, 16)

    def test_yellow_70_to_89(self) -> None:
        r, g, b = color_for_percent(75.0)
        assert (r, g, b) == (202, 135, 0)

    def test_red_at_90(self) -> None:
        r, g, b = color_for_percent(95.0)
        assert (r, g, b) == (220, 38, 38)

    def test_boundary_70(self) -> None:
        r, g, b = color_for_percent(70.0)
        assert (r, g, b) == (202, 135, 0)

    def test_boundary_90(self) -> None:
        r, g, b = color_for_percent(90.0)
        assert (r, g, b) == (220, 38, 38)


@pytest.mark.unit
class TestGetCpuInfo:
    @patch("windows_control_center.core.platform.system_info.psutil")
    def test_returns_cpu_info(self, mock_psutil: MagicMock) -> None:
        mock_psutil.cpu_percent.return_value = 45.0
        mock_psutil.cpu_count.side_effect = lambda logical=True: 4 if logical else 2
        mock_freq = MagicMock()
        mock_freq.current = 3500.0
        mock_psutil.cpu_freq.return_value = mock_freq

        result = get_cpu_info()
        assert isinstance(result, CpuInfo)
        assert result.percent == 45.0
        assert result.core_count == 2
        assert result.logical_count == 4
        assert result.frequency_mhz == 3500.0


@pytest.mark.unit
class TestGetMemoryInfo:
    @patch("windows_control_center.core.platform.system_info.psutil")
    def test_returns_memory_info(self, mock_psutil: MagicMock) -> None:
        mock_mem = MagicMock()
        mock_mem.total = 16 * 1024**3
        mock_mem.used = 8 * 1024**3
        mock_mem.available = 8 * 1024**3
        mock_mem.percent = 50.0
        mock_psutil.virtual_memory.return_value = mock_mem

        result = get_memory_info()
        assert isinstance(result, MemoryInfo)
        assert result.percent == 50.0
        assert result.total_gb == 16.0


@pytest.mark.unit
class TestGetNetworkInfo:
    @patch("windows_control_center.core.platform.system_info.psutil")
    @patch("windows_control_center.core.platform.system_info.socket")
    def test_returns_network_info(
        self, mock_socket: MagicMock, mock_psutil: MagicMock
    ) -> None:
        mock_counters = MagicMock()
        mock_counters.bytes_sent = 1000
        mock_counters.bytes_recv = 2000
        mock_psutil.net_io_counters.return_value = mock_counters
        mock_psutil.net_connections.return_value = [1, 2, 3]
        mock_socket.gethostname.return_value = "test-pc"

        result = get_network_info()
        assert isinstance(result, NetworkInfo)
        assert result.bytes_sent == 1000
        assert result.connections == 3
        assert result.hostname == "test-pc"


@pytest.mark.unit
class TestGetSnapshot:
    @patch("windows_control_center.core.platform.system_info.get_network_info")
    @patch("windows_control_center.core.platform.system_info.get_disk_info")
    @patch("windows_control_center.core.platform.system_info.get_memory_info")
    @patch("windows_control_center.core.platform.system_info.get_cpu_info")
    def test_returns_snapshot(
        self,
        mock_cpu: MagicMock,
        mock_mem: MagicMock,
        mock_disk: MagicMock,
        mock_net: MagicMock,
    ) -> None:
        mock_cpu.return_value = CpuInfo(percent=10.0, core_count=2, logical_count=4, frequency_mhz=None)
        mock_mem.return_value = MemoryInfo(total_gb=16.0, used_gb=8.0, available_gb=8.0, percent=50.0)
        mock_disk.return_value = []
        mock_net.return_value = NetworkInfo(bytes_sent=0, bytes_recv=0, connections=0, hostname="test")

        snap = get_snapshot()
        assert isinstance(snap, SystemSnapshot)
        assert snap.cpu.percent == 10.0
