"""Domain models for the operation framework.

Every state-changing system action must be represented as an OperationRequest
and produce a structured OperationResult. Raw command strings, exit codes, or
boolean flags must not be used as the primary result contract.
"""

from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum, auto
from typing import Any


class RiskLevel(Enum):
    """Risk classification for system-changing operations.

    Operations at CRITICAL level are blocked by default and require explicit
    advanced-mode enablement. No operation should be downgraded from its true
    risk level to bypass safeguards.
    """

    READ_ONLY = "read_only"
    LOW = "low"
    MODERATE = "moderate"
    HIGH = "high"
    CRITICAL = "critical"

    @property
    def requires_confirmation(self) -> bool:
        """Return True if this level mandates a user confirmation dialog."""
        return self in (RiskLevel.MODERATE, RiskLevel.HIGH, RiskLevel.CRITICAL)

    @property
    def requires_elevation(self) -> bool:
        """Return True if this level typically requires administrator privileges."""
        return self in (RiskLevel.HIGH, RiskLevel.CRITICAL)

    @property
    def is_blocked_in_normal_mode(self) -> bool:
        """Return True if this level is blocked outside advanced mode."""
        return self == RiskLevel.CRITICAL

    @property
    def display_label(self) -> str:
        """Return a human-readable label for UI display."""
        labels = {
            RiskLevel.READ_ONLY: "Read Only",
            RiskLevel.LOW: "Low Risk",
            RiskLevel.MODERATE: "Moderate Risk",
            RiskLevel.HIGH: "High Risk",
            RiskLevel.CRITICAL: "Critical",
        }
        return labels[self]


class OperationStatus(Enum):
    """Lifecycle state of an operation."""

    PENDING = auto()
    VALIDATING = auto()
    AWAITING_CONFIRMATION = auto()
    RUNNING = auto()
    CANCELLING = auto()
    SUCCEEDED = auto()
    FAILED = auto()
    CANCELLED = auto()
    TIMED_OUT = auto()


@dataclass
class OperationRequest:
    """Describes a state-changing system operation before execution.

    The operation_id is unique per request instance. The correlation_id links
    the operation to log records and error reports.
    """

    operation_name: str
    module_id: str
    risk_level: RiskLevel
    description: str
    target: str = ""
    parameters: dict[str, Any] = field(default_factory=dict)
    requires_elevation: bool = False
    supports_cancellation: bool = False
    operation_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    correlation_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    created_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class OperationResult:
    """Structured result from an executed operation.

    Callers must check `status` rather than assuming success. A successful
    exit code from an external process is not sufficient — the actual system
    state must be verified and reflected here.
    """

    operation_id: str
    operation_name: str
    status: OperationStatus
    message: str = ""
    error_title: str | None = None
    error_explanation: str | None = None
    error_correlation_id: str | None = None
    technical_details: str | None = None
    rollback_available: bool = False
    rollback_description: str = ""
    duration_ms: int | None = None
    completed_at: datetime | None = None

    @property
    def succeeded(self) -> bool:
        """Return True only when the operation completed successfully."""
        return self.status == OperationStatus.SUCCEEDED

    @property
    def failed(self) -> bool:
        """Return True when the operation ended in a failure state."""
        return self.status == OperationStatus.FAILED

    @property
    def was_cancelled(self) -> bool:
        """Return True when the operation was explicitly cancelled."""
        return self.status == OperationStatus.CANCELLED
