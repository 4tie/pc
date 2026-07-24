"""Operation manager for coordinating async operations.

The OperationManager provides a central point for executing and tracking
state-changing operations through the operation framework. It integrates
with Qt's signal/slot mechanism for async coordination.
"""

from __future__ import annotations

from typing import Any

from PySide6.QtCore import QObject, Signal


class OperationManager(QObject):
    """Central manager for async operations.

    Coordinates operation execution, progress tracking, and result reporting
    through Qt signals. This allows ViewModels to initiate operations without
    blocking the UI thread.
    """

    operation_started = Signal(str)
    """Emitted when an operation starts. Args: operation_id"""

    operation_finished = Signal(str, object)
    """Emitted when an operation completes. Args: operation_id, result"""

    operation_failed = Signal(str, Exception)
    """Emitted when an operation fails. Args: operation_id, error"""

    operation_progress = Signal(str, int, str)
    """Emitted for progress updates. Args: operation_id, percent, message"""

    def __init__(self, parent: QObject | None = None) -> None:
        """Initialize the operation manager.

        Args:
            parent: Optional parent QObject for Qt ownership
        """
        super().__init__(parent)
        self._active_operations: dict[str, Any] = {}

    def execute_operation(
        self,
        operation_id: str,
        operation_func: Any,
    ) -> None:
        """Execute an operation asynchronously.

        Args:
            operation_id: Unique identifier for this operation
            operation_func: Callable that executes the operation
        """
        self._active_operations[operation_id] = operation_func
        self.operation_started.emit(operation_id)

        # For now, execute synchronously on the calling thread
        # In a full implementation, this would use QThreadPool or similar
        try:
            result = operation_func()
            self.operation_finished.emit(operation_id, result)
        except Exception as exc:
            self.operation_failed.emit(operation_id, exc)
        finally:
            self._active_operations.pop(operation_id, None)

    def cancel_operation(self, operation_id: str) -> bool:
        """Cancel an active operation.

        Args:
            operation_id: ID of the operation to cancel

        Returns:
            True if the operation was cancelled, False if not found or not cancellable
        """
        if operation_id in self._active_operations:
            # In a full implementation, this would signal the operation to stop
            self._active_operations.pop(operation_id, None)
            return True
        return False

    def is_operation_active(self, operation_id: str) -> bool:
        """Check if an operation is currently active.

        Args:
            operation_id: ID of the operation to check

        Returns:
            True if the operation is active
        """
        return operation_id in self._active_operations
