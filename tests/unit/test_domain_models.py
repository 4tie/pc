"""Unit tests for domain models."""

from __future__ import annotations

import pytest

from windows_control_center.domain.models.system import (
    CommandResult,
    ProcessInfo,
    RegistryValue,
    ServiceInfo,
    StartupItem,
)


@pytest.mark.unit
class TestProcessInfo:
    def test_creation(self) -> None:
        p = ProcessInfo(
            pid=1234,
            name="test.exe",
            cpu_percent=50.0,
            memory_mb=100.0,
            status="running",
            username="user",
            create_time=1000.0,
            command_line="test.exe --arg",
        )
        assert p.pid == 1234
        assert p.name == "test.exe"

    def test_frozen(self) -> None:
        p = ProcessInfo(
            pid=1, name="a", cpu_percent=0, memory_mb=0,
            status="", username="", create_time=0, command_line="",
        )
        with pytest.raises(AttributeError):
            p.pid = 2  # type: ignore[misc]


@pytest.mark.unit
class TestServiceInfo:
    def test_creation(self) -> None:
        s = ServiceInfo(
            name="Spooler",
            display_name="Print Spooler",
            status="RUNNING",
            start_type="AUTO_START",
            pid=100,
            description="Print service",
        )
        assert s.name == "Spooler"
        assert s.pid == 100

    def test_pid_none(self) -> None:
        s = ServiceInfo(
            name="Test", display_name="Test", status="STOPPED",
            start_type="DEMAND_START", pid=None, description="",
        )
        assert s.pid is None


@pytest.mark.unit
class TestStartupItem:
    def test_creation(self) -> None:
        item = StartupItem(
            name="MyApp",
            path="C:\\MyApp.exe",
            location="HKCU",
            enabled=True,
            command="C:\\MyApp.exe",
        )
        assert item.name == "MyApp"
        assert item.enabled is True


@pytest.mark.unit
class TestRegistryValue:
    def test_creation(self) -> None:
        rv = RegistryValue(name="Test", type="REG_SZ", data="hello")
        assert rv.name == "Test"
        assert rv.data == "hello"


@pytest.mark.unit
class TestCommandResult:
    def test_creation(self) -> None:
        r = CommandResult(
            exit_code=0, stdout="ok", stderr="", duration_ms=100
        )
        assert r.exit_code == 0
        assert r.timed_out is False

    def test_timed_out(self) -> None:
        r = CommandResult(
            exit_code=-1, stdout="", stderr="timeout",
            duration_ms=30000, timed_out=True,
        )
        assert r.timed_out is True
