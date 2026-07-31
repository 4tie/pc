"""Unit tests for System Deployment module."""

from __future__ import annotations

from unittest.mock import MagicMock

import pytest

from windows_control_center.domain.models.deployment import (
    DeploymentAction,
    DeploymentActionResult,
    DeploymentStatus,
)
from windows_control_center.modules.system_deployment.viewmodel import SystemDeploymentViewModel


@pytest.mark.unit
class TestSystemDeploymentViewModel:
    def _make_action(self, action_id: str) -> DeploymentAction:
        return DeploymentAction(
            id=action_id,
            name=f"Action {action_id}",
            description=f"Description for {action_id}",
            risk_level=MagicMock(value="moderate"),
            category="Test",
            estimated_duration="30 seconds",
        )

    def _make_result(self, action_id: str, status: DeploymentStatus) -> DeploymentActionResult:
        return DeploymentActionResult(
            action_id=action_id,
            status=status,
            message="Test result",
            technical_details="",
            duration_ms=100,
        )

    def test_load_actions(self) -> None:
        vm = SystemDeploymentViewModel()
        actions = vm.load_actions()
        assert len(actions) == 6
        action_ids = [a.id for a in actions]
        assert "remove_bloatware" in action_ids
        assert "disable_telemetry" in action_ids
        assert "disable_background_services" in action_ids
        assert "remove_onedrive" in action_ids
        assert "block_windows_update" in action_ids
        assert "setup_coding_environment" in action_ids

    def test_get_action(self) -> None:
        vm = SystemDeploymentViewModel()
        vm._actions = [
            self._make_action("test_action"),
        ]
        action = vm.get_action("test_action")
        assert action is not None
        assert action.id == "test_action"

    def test_get_action_not_found(self) -> None:
        vm = SystemDeploymentViewModel()
        action = vm.get_action("nonexistent")
        assert action is None

    def test_get_result(self) -> None:
        vm = SystemDeploymentViewModel()
        result = self._make_result("test_action", DeploymentStatus.COMPLETED)
        vm._results = {"test_action": result}
        retrieved = vm.get_result("test_action")
        assert retrieved is not None
        assert retrieved.status == DeploymentStatus.COMPLETED

    def test_get_result_not_found(self) -> None:
        vm = SystemDeploymentViewModel()
        result = vm.get_result("nonexistent")
        assert result is None

    def test_execute_action_without_operation_manager(self) -> None:
        service = MagicMock()
        service.execute_action.return_value = self._make_result("test", DeploymentStatus.COMPLETED)
        vm = SystemDeploymentViewModel(service=service, operation_manager=None)
        vm._actions = [self._make_action("test")]
        vm.execute_action("test", "Dev")
        # Should execute synchronously
        assert service.execute_action.called
        assert "test" in vm._results

    def test_execute_action_already_running(self) -> None:
        vm = SystemDeploymentViewModel()
        vm._actions = [self._make_action("test")]
        vm._running_actions.add("test")
        vm.execute_action("test", "Dev")
        # Should not execute again
        assert "test" in vm._running_actions

    def test_execute_action_not_found(self) -> None:
        vm = SystemDeploymentViewModel()
        vm.execute_action("nonexistent", "Dev")
        # Should not crash, just log error

    def test_execute_action_with_operation_manager(self) -> None:
        service = MagicMock()
        op_manager = MagicMock()
        vm = SystemDeploymentViewModel(service=service, operation_manager=op_manager)
        vm._actions = [self._make_action("test")]
        vm.execute_action("test", "Dev")
        # Should delegate to operation manager
        assert op_manager.execute_operation.called

    def test_is_running(self) -> None:
        vm = SystemDeploymentViewModel()
        vm._running_actions.add("test")
        assert vm.is_running("test") is True
        assert vm.is_running("other") is False

    def test_get_all_results(self) -> None:
        vm = SystemDeploymentViewModel()
        vm._results = {
            "action1": self._make_result("action1", DeploymentStatus.COMPLETED),
            "action2": self._make_result("action2", DeploymentStatus.FAILED),
        }
        results = vm.get_all_results()
        assert len(results) == 2

    def test_refresh(self) -> None:
        vm = SystemDeploymentViewModel()
        vm._actions = []
        vm.refresh()
        # Should reload actions
        assert len(vm._actions) == 6

    def test_on_action_complete(self) -> None:
        vm = SystemDeploymentViewModel()
        vm._running_actions.add("test")
        result = self._make_result("test", DeploymentStatus.COMPLETED)
        vm._on_action_complete("test", result)
        assert "test" not in vm._running_actions
        assert vm._results["test"] == result

    def test_on_action_error(self) -> None:
        vm = SystemDeploymentViewModel()
        vm._running_actions.add("test")
        error = Exception("Test error")
        vm._on_action_error("test", error)
        assert "test" not in vm._running_actions

    def test_on_operation_finished(self) -> None:
        vm = SystemDeploymentViewModel()
        vm._running_actions.add("test")
        result = self._make_result("test", DeploymentStatus.COMPLETED)
        vm._on_operation_finished("test", result)
        assert "test" not in vm._running_actions
        assert vm._results["test"] == result

    def test_on_operation_error(self) -> None:
        vm = SystemDeploymentViewModel()
        vm._running_actions.add("test")
        error = Exception("Test error")
        vm._on_operation_error("test", error)
        assert "test" not in vm._running_actions

    def test_execute_all(self) -> None:
        service = MagicMock()
        service.execute_action.return_value = self._make_result(
            "test", DeploymentStatus.COMPLETED
        )
        service.list_actions.return_value = [
            self._make_action("action1"),
            self._make_action("action2"),
        ]
        op_manager = MagicMock()
        vm = SystemDeploymentViewModel(service=service, operation_manager=op_manager)
        vm.load_actions()
        vm.execute_all("Dev")
        # Should execute all loaded actions
        assert op_manager.execute_operation.call_count == 2

    def test_execute_all_without_actions_loaded(self) -> None:
        service = MagicMock()
        service.list_actions.return_value = [
            self._make_action("test1"),
            self._make_action("test2"),
        ]
        op_manager = MagicMock()
        vm = SystemDeploymentViewModel(service=service, operation_manager=op_manager)
        vm.execute_all("Dev")
        # Should load actions first, then execute
        assert service.list_actions.called
        assert op_manager.execute_operation.call_count == 2
