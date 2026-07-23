"""Application lifecycle state definitions."""

from __future__ import annotations

from enum import Enum, auto


class AppLifecycle(Enum):
    """Ordered states of the application lifecycle.

    The bootstrap sequence advances through these states in order.
    If startup fails, the lifecycle is set to STOPPED.
    """

    INITIALIZING = auto()
    """Bootstrap has started; no subsystems are configured yet."""

    LOGGING_CONFIGURED = auto()
    """Structured logging is active."""

    PLATFORM_VERIFIED = auto()
    """The platform has been checked (Windows confirmed or non-Windows noted)."""

    CONFIGURATION_LOADED = auto()
    """Application configuration has been loaded and validated."""

    CONTAINER_READY = auto()
    """The dependency container is built and core services are registered."""

    MODULES_REGISTERED = auto()
    """All module descriptors have been registered in the module registry."""

    UI_STATE_RESTORED = auto()
    """Window geometry and UI state have been restored from persistence."""

    WINDOW_SHOWN = auto()
    """The main window is visible and accepting user input."""

    RUNNING = auto()
    """The Qt application event loop is running."""

    SHUTTING_DOWN = auto()
    """A clean shutdown has been requested."""

    STOPPED = auto()
    """The application has exited or failed to start."""
