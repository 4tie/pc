"""Unit tests for process service."""

from __future__ import annotations

from unittest.mock import MagicMock, patch

import pytest

from windows_control_center.core.operations.model import OperationStatus
from windows_control_center.core.services.process_service import ProcessService


@pytest.mark.unit
class TestProcessService:
    @patch("windows_control_center.core.services.process_service.psutil")
    def test_list_processes(self, mock_psutil: MagicMock) -> None:
        mock_proc = MagicMock()
        mock_proc.info = {
            "pid": 100,
            "name": "test.exe",
            "cpu_percent": 10.0,
            "memory_info": MagicMock(rss=1024 * 1024),
            "status": "running",
            "username": "user",
            "create_time": 1000.0,
            "cmdline": ["test.exe", "--arg"],
        }
        mock_psutil.process_iter.return_value = [mock_proc]
        mock_psutil.NoSuchProcess = type("NoSuchProcess", (Exception,), {})
        mock_psutil.AccessDenied = type("AccessDenied", (Exception,), {})
        mock_psutil.ZombieProcess = type("ZombieProcess", (Exception,), {})

        svc = ProcessService()
        result = svc.list_processes()

        assert len(result) == 1
        assert result[0].pid == 100
        assert result[0].name == "test.exe"

    @patch("windows_control_center.core.services.process_service.psutil")
    def test_list_processes_skips_access_denied(self, mock_psutil: MagicMock) -> None:
        access_err = type("AccessDenied", (Exception,), {})
        mock_proc = MagicMock()
        type(mock_proc).info = property(
            lambda self: (_ for _ in ()).throw(access_err("denied"))
        )
        mock_psutil.process_iter.return_value = [mock_proc]
        mock_psutil.NoSuchProcess = type("NoSuchProcess", (Exception,), {})
        mock_psutil.AccessDenied = access_err
        mock_psutil.ZombieProcess = type("ZombieProcess", (Exception,), {})

        svc = ProcessService()
        result = svc.list_processes()
        assert len(result) == 0

    @patch("windows_control_center.core.services.process_service.psutil")
    def test_get_process(self, mock_psutil: MagicMock) -> None:
        mock_proc = MagicMock()
        mock_proc.as_dict.return_value = {
            "pid": 200,
            "name": "proc.exe",
            "cpu_percent": 5.0,
            "memory_info": MagicMock(rss=2 * 1024 * 1024),
            "status": "sleeping",
            "username": "admin",
            "create_time": 2000.0,
            "cmdline": ["proc.exe"],
        }
        mock_psutil.Process.return_value = mock_proc

        svc = ProcessService()
        result = svc.get_process(200)

        assert result.pid == 200
        assert result.name == "proc.exe"

    @patch("windows_control_center.core.services.process_service.psutil")
    def test_get_process_not_found(self, mock_psutil: MagicMock) -> None:
        mock_psutil.NoSuchProcess = type("NoSuchProcess", (Exception,), {})
        mock_psutil.Process.side_effect = mock_psutil.NoSuchProcess("gone")
        mock_psutil.AccessDenied = type("AccessDenied", (Exception,), {})

        svc = ProcessService()
        with pytest.raises(Exception):
            svc.get_process(999)

    @patch("windows_control_center.core.services.process_service.psutil")
    def test_terminate_process(self, mock_psutil: MagicMock) -> None:
        mock_proc = MagicMock()
        mock_proc.name.return_value = "test.exe"
        mock_psutil.Process.return_value = mock_proc

        svc = ProcessService()
        result = svc.terminate_process(100)

        assert result.status == OperationStatus.SUCCEEDED
        mock_proc.terminate.assert_called_once()

    @patch("windows_control_center.core.services.process_service.psutil")
    def test_terminate_not_found(self, mock_psutil: MagicMock) -> None:
        mock_psutil.NoSuchProcess = type("NoSuchProcess", (Exception,), {})
        mock_psutil.Process.side_effect = mock_psutil.NoSuchProcess("gone")

        svc = ProcessService()
        result = svc.terminate_process(999)

        assert result.status == OperationStatus.FAILED
