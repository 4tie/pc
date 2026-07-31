"""Domain models for system deployment actions."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum, auto

from windows_control_center.core.operations.model import RiskLevel


class DeploymentStatus(Enum):
    """Execution status for a deployment action."""

    IDLE = auto()
    """Action has not been executed."""

    RUNNING = auto()
    """Action is currently executing."""

    COMPLETED = auto()
    """Action completed successfully."""

    FAILED = auto()
    """Action failed with an error."""


@dataclass(frozen=True)
class DeploymentAction:
    """Describes a system deployment action that can be executed."""

    id: str
    """Unique identifier for the action."""

    name: str
    """Human-readable name of the action."""

    description: str
    """Detailed description of what the action does."""

    risk_level: RiskLevel
    """Risk level of this action."""

    category: str
    """Category grouping (e.g., 'Privacy', 'Performance', 'System')."""

    estimated_duration: str
    """Estimated execution time (e.g., '30 seconds', '2 minutes')."""


@dataclass(frozen=True)
class DeploymentActionResult:
    """Result from executing a deployment action."""

    action_id: str
    """ID of the action that was executed."""

    status: DeploymentStatus
    """Final status of the action."""

    message: str
    """Human-readable result message."""

    technical_details: str = ""
    """Technical details about the execution (for error cases)."""

    duration_ms: int = 0
    """Execution duration in milliseconds."""
