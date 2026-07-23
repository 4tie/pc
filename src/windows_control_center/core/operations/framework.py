"""Operation framework abstract base.

Concrete operation executors in the infrastructure layer must subclass
OperationFramework and implement execute(). The framework enforces that every
state-changing action is validated, confirmed, executed, and audited.
"""

from __future__ import annotations

import abc
import uuid

from windows_control_center.core.operations.model import OperationRequest, OperationResult


class OperationFramework(abc.ABC):
    """Abstract base for operation executors.

    Subclasses must implement execute() in the infrastructure layer.
    No UI or view-model code should subclass this directly.
    """

    @abc.abstractmethod
    def execute(self, request: OperationRequest) -> OperationResult:
        """Execute the given operation request and return a structured result.

        Must never return a fabricated successful result. The actual system
        state must be verified before setting status to SUCCEEDED.
        """

    def generate_operation_id(self) -> str:
        """Return a new unique operation identifier."""
        return str(uuid.uuid4())
