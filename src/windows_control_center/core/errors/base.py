"""Typed application error hierarchy for Windows Control Center.

Every error shown to the user must carry:
- A human-readable title
- A human-readable explanation
- A suggested next action
- Technical details (expandable in UI)
- A correlation ID linking it to log records

Secrets, tokens, and sensitive command arguments must never appear in these fields.
"""

from __future__ import annotations

import uuid


class AppError(Exception):
    """Base class for all Windows Control Center application errors."""

    def __init__(
        self,
        title: str,
        explanation: str,
        suggested_action: str = "",
        technical_details: str = "",
        correlation_id: str | None = None,
    ) -> None:
        super().__init__(title)
        self.title = title
        self.explanation = explanation
        self.suggested_action = suggested_action
        self.technical_details = technical_details
        self.correlation_id = correlation_id or str(uuid.uuid4())

    def __str__(self) -> str:
        return f"[{self.correlation_id}] {self.title}: {self.explanation}"

    def __repr__(self) -> str:
        return (
            f"{self.__class__.__name__}("
            f"title={self.title!r}, "
            f"correlation_id={self.correlation_id!r})"
        )


class UnsupportedPlatformError(AppError):
    """Raised when the application is executed on an unsupported operating system."""

    def __init__(
        self,
        platform_name: str,
        correlation_id: str | None = None,
    ) -> None:
        super().__init__(
            title="Unsupported Platform",
            explanation=(
                f"Windows Control Center requires Windows 10 22H2 or a supported "
                f"Windows 11 version. The detected platform is: {platform_name}"
            ),
            suggested_action="Run this application on a supported Windows system.",
            technical_details=f"Detected platform: {platform_name}",
            correlation_id=correlation_id,
        )
        self.platform_name = platform_name


class PermissionDeniedError(AppError):
    """Raised when a required permission is not available."""


class ElevationRequiredError(AppError):
    """Raised when an operation requires administrator elevation."""


class ValidationError(AppError):
    """Raised when input or data validation fails."""


class OperationCancelledError(AppError):
    """Raised when the user cancels an in-progress operation."""


class OperationTimeoutError(AppError):
    """Raised when an operation exceeds its allowed execution time."""


class WindowsApiError(AppError):
    """Raised when a Windows API call fails unexpectedly."""


class PowerShellExecutionError(AppError):
    """Raised when a PowerShell script fails to execute or returns an error."""


class CommandExecutionError(AppError):
    """Raised when a controlled command execution fails."""


class RegistryOperationError(AppError):
    """Raised when a Windows Registry operation fails."""


class ServiceOperationError(AppError):
    """Raised when a Windows service operation fails."""


class ProcessOperationError(AppError):
    """Raised when a process management operation fails."""


class WingetOperationError(AppError):
    """Raised when a Winget package management operation fails."""


class UpdateOperationError(AppError):
    """Raised when a Windows Update operation fails."""


class ConfigurationError(AppError):
    """Raised when application configuration is invalid or cannot be loaded."""


class PersistenceError(AppError):
    """Raised when data cannot be saved to or loaded from persistent storage."""


class NetworkOperationError(AppError):
    """Raised when a network diagnostic or configuration operation fails."""


class FeatureUnavailableError(AppError):
    """Raised when a requested feature is not available on the current system."""


class InstalledSoftwareOperationError(AppError):
    """Raised when an installed software query operation fails."""


class SecurityOperationError(AppError):
    """Raised when a security (Defender/firewall) operation fails."""


class BackupOperationError(AppError):
    """Raised when a backup or restore point operation fails."""


class FirewallOperationError(AppError):
    """Raised when a firewall rule operation fails."""


class CleanupOperationError(AppError):
    """Raised when a disk cleanup operation fails."""


class TweakOperationError(AppError):
    """Raised when a system tweak operation fails."""


class OllamaConnectionError(AppError):
    """Raised when the Ollama server cannot be reached."""


class OllamaModelNotFoundError(AppError):
    """Raised when a requested Ollama model is not installed."""
