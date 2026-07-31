"""System deployment module — ViewModel for system preparation actions."""

from __future__ import annotations

from typing import Any

import structlog
from PySide6.QtCore import QObject, Signal

from windows_control_center.core.operations.manager import OperationManager
from windows_control_center.core.services.deployment_service import SystemDeploymentService
from windows_control_center.domain.models.deployment import (
    DeploymentAction,
    DeploymentActionResult,
)

_log: Any = structlog.get_logger(__name__)


class SystemDeploymentViewModel(QObject):
    """ViewModel for system deployment actions."""

    # Signals for async operations
    actions_loaded = Signal(list)  # list[DeploymentAction]
    action_started = Signal(str)  # action_id
    action_progress = Signal(str, int, str)  # action_id, percent, message
    action_completed = Signal(str, object)  # action_id, DeploymentActionResult
    action_failed = Signal(str, Exception)  # action_id, error
    all_actions_completed = Signal(list)  # list[DeploymentActionResult]

    def __init__(
        self,
        service: SystemDeploymentService | None = None,
        operation_manager: OperationManager | None = None,
        parent: QObject | None = None,
    ) -> None:
        super().__init__(parent)
        self._service = service or SystemDeploymentService()
        self._operation_manager = operation_manager
        self._actions: list[DeploymentAction] = []
        self._results: dict[str, DeploymentActionResult] = {}
        self._running_actions: set[str] = set()

        # Connect to operation manager signals for async operation results
        if self._operation_manager:
            self._operation_manager.operation_finished.connect(self._on_operation_finished)
            self._operation_manager.operation_failed.connect(self._on_operation_error)

    def load_actions(self) -> list[DeploymentAction]:
        """Load available deployment actions."""
        self._actions = self._service.list_actions()
        self.actions_loaded.emit(self._actions)
        return list(self._actions)

    def get_action(self, action_id: str) -> DeploymentAction | None:
        """Get an action by ID."""
        for action in self._actions:
            if action.id == action_id:
                return action
        return None

    def get_result(self, action_id: str) -> DeploymentActionResult | None:
        """Get the result for an action."""
        return self._results.get(action_id)

    def execute_action(self, action_id: str, environment_name: str = "Dev") -> None:
        """Execute a single deployment action."""
        action = self.get_action(action_id)
        if not action:
            _log.error("action_not_found", action_id=action_id)
            return

        if action_id in self._running_actions:
            _log.warning("action_already_running", action_id=action_id)
            return

        self._running_actions.add(action_id)
        self.action_started.emit(action_id)
        self.action_progress.emit(action_id, 0, f"Starting: {action.name}")

        if self._operation_manager:
            # Execute via OperationManager for async handling
            self._operation_manager.execute_operation(
                operation_id=action_id,
                operation_func=lambda: self._execute_action_sync(action_id, environment_name),
            )
        else:
            # Fallback to synchronous execution
            try:
                result = self._execute_action_sync(action_id, environment_name)
                self._on_action_complete(action_id, result)
            except Exception as exc:
                self._on_action_error(action_id, exc)

    def _execute_action_sync(
        self, action_id: str, environment_name: str = "Dev"
    ) -> DeploymentActionResult:
        """Synchronous execution of an action."""
        self.action_progress.emit(action_id, 50, "Executing...")
        result = self._service.execute_action(action_id, environment_name)
        self.action_progress.emit(action_id, 100, "Completed")
        return result

    def _on_operation_finished(self, operation_id: str, result: Any) -> None:
        """Handle operation completion from OperationManager."""
        self._on_action_complete(operation_id, result)

    def _on_action_complete(self, action_id: str, result: Any) -> None:
        """Handle action completion."""
        self._running_actions.discard(action_id)
        self._results[action_id] = result
        self.action_completed.emit(action_id, result)

    def _on_operation_error(self, operation_id: str, error: Exception) -> None:
        """Handle operation failure from OperationManager."""
        self._on_action_error(operation_id, error)

    def _on_action_error(self, action_id: str, error: Exception) -> None:
        """Handle action failure."""
        self._running_actions.discard(action_id)
        _log.error("action_execution_failed", action_id=action_id, error=str(error))
        self.action_failed.emit(action_id, error)

    def execute_all(self, environment_name: str = "Dev") -> None:
        """Execute all deployment actions in sequence."""
        if not self._actions:
            self.load_actions()

        _log.info("executing_all_actions", count=len(self._actions))

        # Execute actions one by one
        for action in self._actions:
            self.execute_action(action.id, environment_name)

    def is_running(self, action_id: str) -> bool:
        """Check if an action is currently running."""
        return action_id in self._running_actions

    def get_all_results(self) -> list[DeploymentActionResult]:
        """Get all action results."""
        return list(self._results.values())

    def refresh(self) -> list[DeploymentAction]:
        """Reload actions from service."""
        return self.load_actions()
