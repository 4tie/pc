"""Unit tests for Task Manager module."""

from __future__ import annotations

from unittest.mock import MagicMock, patch

import pytest

from windows_control_center.core.operations.model import OperationStatus
from windows_control_center.core.services.process_service import ProcessService
from windows_control_center.domain.models.system import ProcessInfo
from windows_control_center.modules.task_manager.viewmodel import TaskManagerViewModel


@pytest.mark.unit
class TestTaskManagerViewModel:
    def _make_proc(self, pid: int, name: str) -> ProcessInfo:
        return ProcessInfo(
            pid=pid,
            name=name,
            cpu_percent=10.0,
            memory_mb=50.0,
            status="running",
            username="user",
            create_time=1000.0,
            command_line=f"{name} --arg",
        )

    @patch.object(ProcessService, "list_processes")
    def test_load_processes(self, mock_list: MagicMock) -> None:
        mock_list.return_value = [
            self._make_proc(100, "test.exe"),
            self._make_proc(200, "other.exe"),
        ]
        vm = TaskManagerViewModel()
        result = vm.load_processes()
        assert len(result) == 2

    def test_filter_by_name(self) -> None:
        vm = TaskManagerViewModel()
        vm._processes = [
            self._make_proc(1, "chrome.exe"),
            self._make_proc(2, "firefox.exe"),
        ]
        result = vm.set_filter("chrome")
        assert len(result) == 1
        assert result[0].name == "chrome.exe"

    def test_filter_by_pid(self) -> None:
        vm = TaskManagerViewModel()
        vm._processes = [
            self._make_proc(100, "A.exe"),
            self._make_proc(200, "B.exe"),
        ]
        result = vm.set_filter("100")
        assert len(result) == 1
        assert result[0].pid == 100

    def test_filter_by_user(self) -> None:
        vm = TaskManagerViewModel()
        vm._processes = [
            ProcessInfo(1, "a.exe", 0, 0, "running", "admin", 0, ""),
            ProcessInfo(2, "b.exe", 0, 0, "running", "user", 0, ""),
        ]
        result = vm.set_filter("admin")
        assert len(result) == 1
        assert result[0].username == "admin"

    @patch.object(ProcessService, "terminate_process")
    def test_terminate_process(self, mock_term: MagicMock) -> None:
        mock_term.return_value = MagicMock(
            status=OperationStatus.SUCCEEDED, message="Terminated"
        )
        vm = TaskManagerViewModel()
        result = vm.terminate_process(100)
        assert result.status == OperationStatus.SUCCEEDED
