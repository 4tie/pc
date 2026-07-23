"""Application bootstrap sequence.

Orchestrates the full startup flow:
1. Configure logging (early, so all subsequent errors are captured)
2. Detect platform
3. Load and validate configuration
4. Build dependency container
5. Register modules
6. Start Qt application (Windows only)

On non-Windows platforms the bootstrap completes steps 1–5 and returns
exit code 1 with a clear message. It does not attempt to start Qt.
"""

from __future__ import annotations

import sys
import uuid
from pathlib import Path
from typing import Any

import structlog

from windows_control_center.app.dependency_container import DependencyContainer
from windows_control_center.app.lifecycle import AppLifecycle
from windows_control_center.core.configuration.loader import ConfigLoader
from windows_control_center.core.configuration.schema import AppConfig
from windows_control_center.core.errors.base import AppError, UnsupportedPlatformError
from windows_control_center.core.logging.setup import configure_logging
from windows_control_center.core.platform.detection import is_windows, require_windows
from windows_control_center.modules.registry import (
    ModuleAvailability,
    ModuleDescriptor,
    ModuleRegistry,
)


class Bootstrap:
    """Orchestrates the application startup sequence."""

    def __init__(
        self,
        config_dir: Path | None = None,
        log_dir_override: Path | None = None,
    ) -> None:
        self._config_dir = config_dir
        self._log_dir_override = log_dir_override
        self._lifecycle = AppLifecycle.INITIALIZING
        self._container = DependencyContainer()
        self._correlation_id = str(uuid.uuid4())

    @property
    def lifecycle(self) -> AppLifecycle:
        """Return the current lifecycle state."""
        return self._lifecycle

    @property
    def container(self) -> DependencyContainer:
        """Return the dependency container after bootstrap completes."""
        return self._container

    def run(self) -> int:
        """Execute the full startup sequence.

        Returns:
            0  — application ran and exited normally (Windows, Qt loop ended).
            1  — clean exit on unsupported platform or startup failure.
        """
        try:
            return self._execute()
        except UnsupportedPlatformError as exc:
            _print_platform_error(exc)
            self._lifecycle = AppLifecycle.STOPPED
            return 1
        except AppError as exc:
            print(
                f"Startup failed [{exc.correlation_id}]: {exc.title}",
                file=sys.stderr,
            )
            print(f"  {exc.explanation}", file=sys.stderr)
            if exc.suggested_action:
                print(f"  {exc.suggested_action}", file=sys.stderr)
            self._lifecycle = AppLifecycle.STOPPED
            return 1
        except Exception as exc:  # noqa: BLE001
            print(f"Unexpected startup error: {exc}", file=sys.stderr)
            self._lifecycle = AppLifecycle.STOPPED
            return 1

    # ------------------------------------------------------------------
    # Private helpers
    # ------------------------------------------------------------------

    def _execute(self) -> int:
        log_dir = configure_logging(
            level="DEBUG",
            development_mode=True,
            log_dir_override=self._log_dir_override,
        )
        self._lifecycle = AppLifecycle.LOGGING_CONFIGURED

        log: Any = structlog.get_logger(__name__)
        log.info(
            "logging_configured",
            log_dir=str(log_dir),
            correlation_id=self._correlation_id,
        )

        if not is_windows():
            log.info(
                "non_windows_platform",
                message="Completing infrastructure init without Qt.",
                correlation_id=self._correlation_id,
            )
            self._lifecycle = AppLifecycle.PLATFORM_VERIFIED
            self._init_config(log)
            self._init_container(log)
            self._init_modules(log)
            _print_non_windows_notice()
            self._lifecycle = AppLifecycle.STOPPED
            return 1

        require_windows()
        self._lifecycle = AppLifecycle.PLATFORM_VERIFIED
        log.info("platform_verified", platform="windows", correlation_id=self._correlation_id)

        self._init_config(log)
        self._init_container(log)
        self._init_modules(log)

        return self._start_qt(log)

    def _init_config(self, log: Any) -> None:
        loader = ConfigLoader(config_dir=self._config_dir)
        config = loader.load()
        self._container.register(AppConfig, config)
        self._lifecycle = AppLifecycle.CONFIGURATION_LOADED
        log.info("configuration_loaded", correlation_id=self._correlation_id)

    def _init_container(self, log: Any) -> None:
        module_registry = ModuleRegistry()
        self._container.register(ModuleRegistry, module_registry)
        self._lifecycle = AppLifecycle.CONTAINER_READY
        log.info("container_ready", correlation_id=self._correlation_id)

    def _init_modules(self, log: Any) -> None:
        registry = self._container.resolve(ModuleRegistry)
        _register_all_modules(registry)
        registry.lock()
        self._lifecycle = AppLifecycle.MODULES_REGISTERED
        log.info(
            "modules_registered",
            total=registry.count(),
            available=len(registry.list_available()),
            correlation_id=self._correlation_id,
        )

    def _start_qt(self, log: Any) -> int:
        try:
            from windows_control_center.app.application import create_application
        except ImportError as exc:
            log.error(
                "qt_unavailable",
                error=str(exc),
                correlation_id=self._correlation_id,
            )
            self._lifecycle = AppLifecycle.STOPPED
            return 1

        app = create_application()
        self._lifecycle = AppLifecycle.RUNNING
        log.info("application_running", correlation_id=self._correlation_id)
        exit_code: int = app.exec()
        self._lifecycle = AppLifecycle.STOPPED
        log.info("application_stopped", exit_code=exit_code)
        return exit_code


# ---------------------------------------------------------------------------
# Module registration
# ---------------------------------------------------------------------------

def _register_all_modules(registry: ModuleRegistry) -> None:
    """Register all planned modules. Modules not yet implemented are marked PLANNED."""
    descriptors = [
        ModuleDescriptor("home",             "Home",              nav_order=0),
        ModuleDescriptor("system_information","System Information",nav_order=1,
                         availability=ModuleAvailability.PLANNED, required_phase=3,
                         unavailability_reason="Scheduled for Phase 3."),
        ModuleDescriptor("services",         "Services",          nav_order=2,
                         availability=ModuleAvailability.PLANNED, required_phase=4,
                         unavailability_reason="Scheduled for Phase 4."),
        ModuleDescriptor("startup",          "Startup Apps",      nav_order=3,
                         availability=ModuleAvailability.PLANNED, required_phase=4,
                         unavailability_reason="Scheduled for Phase 4."),
        ModuleDescriptor("task_manager",     "Task Manager",      nav_order=4,
                         availability=ModuleAvailability.PLANNED, required_phase=4,
                         unavailability_reason="Scheduled for Phase 4."),
        ModuleDescriptor("installed_software","Installed Software",nav_order=5,
                         availability=ModuleAvailability.PLANNED, required_phase=5,
                         unavailability_reason="Scheduled for Phase 5."),
        ModuleDescriptor("winget",           "Winget",            nav_order=6,
                         availability=ModuleAvailability.PLANNED, required_phase=5,
                         unavailability_reason="Scheduled for Phase 5."),
        ModuleDescriptor("windows_update",   "Windows Update",    nav_order=7,
                         availability=ModuleAvailability.PLANNED, required_phase=5,
                         unavailability_reason="Scheduled for Phase 5."),
        ModuleDescriptor("drivers",          "Drivers",           nav_order=8,
                         availability=ModuleAvailability.PLANNED, required_phase=5,
                         unavailability_reason="Scheduled for Phase 5."),
        ModuleDescriptor("registry_editor",  "Registry",          nav_order=9,
                         availability=ModuleAvailability.PLANNED, required_phase=6,
                         unavailability_reason="Scheduled for Phase 6."),
        ModuleDescriptor("cleanup",          "Cleanup",           nav_order=10,
                         availability=ModuleAvailability.PLANNED, required_phase=7,
                         unavailability_reason="Scheduled for Phase 7."),
        ModuleDescriptor("security",         "Security",          nav_order=11,
                         availability=ModuleAvailability.PLANNED, required_phase=6,
                         unavailability_reason="Scheduled for Phase 6."),
        ModuleDescriptor("network",          "Network",           nav_order=12,
                         availability=ModuleAvailability.PLANNED, required_phase=6,
                         unavailability_reason="Scheduled for Phase 6."),
        ModuleDescriptor("backup",           "Backup",            nav_order=13,
                         availability=ModuleAvailability.PLANNED, required_phase=6,
                         unavailability_reason="Scheduled for Phase 6."),
        ModuleDescriptor("tweaks",           "Tweaks",            nav_order=14,
                         availability=ModuleAvailability.PLANNED, required_phase=7,
                         unavailability_reason="Scheduled for Phase 7."),
        ModuleDescriptor("ai_assistant",     "AI Assistant",      nav_order=15,
                         availability=ModuleAvailability.PLANNED, required_phase=8,
                         unavailability_reason="Scheduled for Phase 8."),
        ModuleDescriptor("settings",         "Settings",          nav_order=16),
    ]
    for descriptor in descriptors:
        registry.register(descriptor)


# ---------------------------------------------------------------------------
# Console notices
# ---------------------------------------------------------------------------

def _print_platform_error(exc: UnsupportedPlatformError) -> None:
    border = "=" * 60
    print(border, file=sys.stderr)
    print("Windows Control Center — Unsupported Platform", file=sys.stderr)
    print(border, file=sys.stderr)
    print(f"\n{exc.explanation}", file=sys.stderr)
    if exc.suggested_action:
        print(f"\n{exc.suggested_action}", file=sys.stderr)
    print(f"\nCorrelation ID: {exc.correlation_id}", file=sys.stderr)
    print(border, file=sys.stderr)


def _print_non_windows_notice() -> None:
    print(
        "\nWindows Control Center: running on a non-Windows platform.\n"
        "Infrastructure initialised successfully.\n"
        "The application requires Windows 10 22H2 or later to start the UI.",
        file=sys.stderr,
    )
