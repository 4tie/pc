"""Unit tests for System Deployment service."""

from __future__ import annotations

from unittest.mock import MagicMock

import pytest

from windows_control_center.core.services.deployment_service import SystemDeploymentService
from windows_control_center.domain.models.deployment import DeploymentStatus
from windows_control_center.domain.models.system import CommandResult


@pytest.mark.unit
class TestSystemDeploymentService:
    def _make_result(
        self, stdout: str = "", exit_code: int = 0, stderr: str = ""
    ) -> CommandResult:
        return CommandResult(
            exit_code=exit_code, stdout=stdout, stderr=stderr, duration_ms=100
        )

    def _make_svc(self, result: CommandResult) -> SystemDeploymentService:
        powershell = MagicMock()
        powershell.run_command.return_value = result
        return SystemDeploymentService(powershell=powershell)

    def test_list_actions(self) -> None:
        svc = SystemDeploymentService()
        actions = svc.list_actions()
        assert len(actions) == 6
        action_ids = [a.id for a in actions]
        assert "remove_bloatware" in action_ids
        assert "disable_telemetry" in action_ids
        assert "disable_background_services" in action_ids
        assert "remove_onedrive" in action_ids
        assert "block_windows_update" in action_ids
        assert "setup_coding_environment" in action_ids

    def test_remove_bloatware_success(self) -> None:
        svc = self._make_svc(
            self._make_result(stdout="Removed 10 app packages, 0 failed", exit_code=0)
        )
        result = svc.execute_action("remove_bloatware", "Dev")
        assert result.action_id == "remove_bloatware"
        assert result.status == DeploymentStatus.COMPLETED
        assert "completed successfully" in result.message.lower()

    def test_remove_bloatware_failure(self) -> None:
        svc = self._make_svc(self._make_result(stdout="", exit_code=1, stderr="Access denied"))
        result = svc.execute_action("remove_bloatware")
        assert result.action_id == "remove_bloatware"
        assert result.status == DeploymentStatus.FAILED
        assert "failed" in result.message.lower()

    def test_disable_telemetry_success(self) -> None:
        svc = self._make_svc(
            self._make_result(stdout="Telemetry disabled successfully", exit_code=0)
        )
        result = svc.execute_action("disable_telemetry", "Dev")
        assert result.action_id == "disable_telemetry"
        assert result.status == DeploymentStatus.COMPLETED
        assert "disabled" in result.message.lower()

    def test_disable_telemetry_failure(self) -> None:
        svc = self._make_svc(self._make_result(stdout="", exit_code=1, stderr="Registry error"))
        result = svc.execute_action("disable_telemetry")
        assert result.action_id == "disable_telemetry"
        assert result.status == DeploymentStatus.FAILED

    def test_disable_background_services_success(self) -> None:
        svc = self._make_svc(
            self._make_result(
                stdout="Stopped and disabled 3 services, 0 failed", exit_code=0
            )
        )
        result = svc.execute_action("disable_background_services", "Dev")
        assert result.action_id == "disable_background_services"
        assert result.status == DeploymentStatus.COMPLETED

    def test_disable_background_services_failure(self) -> None:
        svc = self._make_svc(self._make_result(stdout="", exit_code=1, stderr="Service not found"))
        result = svc.execute_action("disable_background_services")
        assert result.action_id == "disable_background_services"
        assert result.status == DeploymentStatus.FAILED

    def test_remove_onedrive_success(self) -> None:
        svc = self._make_svc(self._make_result(stdout="OneDrive removal initiated", exit_code=0))
        result = svc.execute_action("remove_onedrive", "Dev")
        assert result.action_id == "remove_onedrive"
        assert result.status == DeploymentStatus.COMPLETED

    def test_remove_onedrive_failure(self) -> None:
        svc = self._make_svc(self._make_result(stdout="", exit_code=1, stderr="Process not found"))
        result = svc.execute_action("remove_onedrive")
        assert result.action_id == "remove_onedrive"
        assert result.status == DeploymentStatus.FAILED

    def test_block_windows_update_success(self) -> None:
        svc = self._make_svc(
            self._make_result(stdout="Windows Update service disabled", exit_code=0)
        )
        result = svc.execute_action("block_windows_update", "Dev")
        assert result.action_id == "block_windows_update"
        assert result.status == DeploymentStatus.COMPLETED

    def test_setup_coding_environment_success(self) -> None:
        svc = self._make_svc(self._make_result(stdout="Created 6 directories, 0 already existed", exit_code=0))
        result = svc.execute_action("setup_coding_environment", "MyDev")
        assert result.action_id == "setup_coding_environment"
        assert result.status == DeploymentStatus.COMPLETED
        assert "MyDev" in result.message

    def test_setup_coding_environment_failure(self) -> None:
        svc = self._make_svc(self._make_result(stdout="", exit_code=1, stderr="Access denied"))
        result = svc.execute_action("setup_coding_environment", "Dev")
        assert result.action_id == "setup_coding_environment"
        assert result.status == DeploymentStatus.FAILED

    def test_block_windows_update_failure(self) -> None:
        svc = self._make_svc(self._make_result(stdout="", exit_code=1, stderr="Access denied"))
        result = svc.execute_action("block_windows_update", "Dev")
        assert result.action_id == "block_windows_update"
        assert result.status == DeploymentStatus.FAILED

    def test_execute_unknown_action(self) -> None:
        svc = SystemDeploymentService()
        result = svc.execute_action("unknown_action", "Dev")
        assert result.action_id == "unknown_action"
        assert result.status == DeploymentStatus.FAILED
        assert "Unknown action ID" in result.message

    def test_bloatware_script_content(self) -> None:
        svc = SystemDeploymentService()
        # Verify the script is generated correctly by checking it's called
        powershell = MagicMock()
        powershell.run_command.return_value = self._make_result(exit_code=0)
        svc._powershell = powershell
        svc.execute_action("remove_bloatware")
        assert powershell.run_command.called
        call_args = powershell.run_command.call_args[0][0]
        assert "Get-AppxPackage" in call_args
        assert "Remove-AppxProvisionedPackage" in call_args
        assert "*Bing*" in call_args
        assert "*Xbox*" in call_args

    def test_telemetry_script_content(self) -> None:
        svc = SystemDeploymentService()
        powershell = MagicMock()
        powershell.run_command.return_value = self._make_result(exit_code=0)
        svc._powershell = powershell
        svc.execute_action("disable_telemetry")
        assert powershell.run_command.called
        call_args = powershell.run_command.call_args[0][0]
        assert "AllowTelemetry" in call_args
        assert "AutoConnectAllowedOEM" in call_args
        assert "DisableSearchBoxSuggestions" in call_args

    def test_services_script_content(self) -> None:
        svc = SystemDeploymentService()
        powershell = MagicMock()
        powershell.run_command.return_value = self._make_result(exit_code=0)
        svc._powershell = powershell
        svc.execute_action("disable_background_services")
        assert powershell.run_command.called
        call_args = powershell.run_command.call_args[0][0]
        assert "DiagTrack" in call_args
        assert "dmwappushservice" in call_args
        assert "SysMain" in call_args
        assert "Stop-Service" in call_args
        assert "Set-Service" in call_args

    def test_onedrive_script_content(self) -> None:
        svc = SystemDeploymentService()
        powershell = MagicMock()
        powershell.run_command.return_value = self._make_result(exit_code=0)
        svc._powershell = powershell
        svc.execute_action("remove_onedrive")
        assert powershell.run_command.called
        call_args = powershell.run_command.call_args[0][0]
        assert "taskkill" in call_args
        assert "OneDrive.exe" in call_args
        assert "OneDriveSetup.exe" in call_args
        assert "/uninstall" in call_args

    def test_windows_update_script_content(self) -> None:
        svc = SystemDeploymentService()
        powershell = MagicMock()
        powershell.run_command.return_value = self._make_result(exit_code=0)
        svc._powershell = powershell
        svc.execute_action("block_windows_update", "Dev")
        assert powershell.run_command.called
        call_args = powershell.run_command.call_args[0][0]
        assert "wuauserv" in call_args
        assert "Stop-Service" in call_args
        assert "Set-Service" in call_args
        assert "Disabled" in call_args

    def test_coding_environment_script_content(self) -> None:
        svc = SystemDeploymentService()
        powershell = MagicMock()
        powershell.run_command.return_value = self._make_result(exit_code=0)
        svc._powershell = powershell
        svc.execute_action("setup_coding_environment", "MyDev")
        assert powershell.run_command.called
        call_args = powershell.run_command.call_args[0][0]
        assert "C:\\MyDev" in call_args
        assert "Projects" in call_args
        assert "Trading" in call_args
        assert "LocalAI" in call_args
        assert "GUI_Workspace" in call_args
        assert "Scripts" in call_args
        assert "DEV_ROOT" in call_args
        assert "PIP_REQUIRE_VIRTUALENV" in call_args
