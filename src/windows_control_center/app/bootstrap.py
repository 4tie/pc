"""Application bootstrap sequence.

Orchestrates the full startup flow:
 1. Configure logging (early, so all subsequent errors are captured)
 2. Detect platform
 3. Load and validate configuration
 4. Build dependency container
 5. Register modules
 6. (Windows only) Apply high-DPI / theme, build services, create main window
 7. Start Qt event loop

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
from windows_control_center.app.state import AppState
from windows_control_center.app.ui_state import UiStateManager
from windows_control_center.core.configuration.loader import ConfigLoader
from windows_control_center.core.configuration.schema import AppConfig
from windows_control_center.core.errors.base import AppError, UnsupportedPlatformError
from windows_control_center.core.logging.setup import configure_logging
from windows_control_center.core.platform.detection import is_windows, require_windows
from windows_control_center.modules.registry import (
    ModuleDescriptor,
    ModuleRegistry,
)

_CRASH_MARKER_FILENAME = ".crash_marker"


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
        self._log_dir: Path | None = None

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
        self._log_dir = configure_logging(
            level="DEBUG",
            development_mode=True,
            log_dir_override=self._log_dir_override,
        )
        self._lifecycle = AppLifecycle.LOGGING_CONFIGURED

        log: Any = structlog.get_logger(__name__)
        log.info(
            "logging_configured",
            log_dir=str(self._log_dir),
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
        self._container.register(ConfigLoader, loader)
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
            from windows_control_center.app.application import (
                apply_initial_theme,
                create_application,
            )
        except ImportError as exc:
            log.error(
                "qt_unavailable",
                error=str(exc),
                correlation_id=self._correlation_id,
            )
            self._lifecycle = AppLifecycle.STOPPED
            return 1

        app = create_application()

        config = self._container.resolve(AppConfig)

        # Apply theme before any widget is created
        apply_initial_theme(config.theme.mode)

        # Build runtime services
        from windows_control_center.app.state import AppState
        from windows_control_center.app.ui_state import UiStateManager
        from windows_control_center.core.operations.manager import OperationManager
        from windows_control_center.ui.notifications.model import NotificationService
        from windows_control_center.ui.tasks.model import TaskService

        app_state = AppState()
        app_state.current_theme = config.theme.mode
        app_state.sidebar_collapsed = config.ui.sidebar_collapsed
        app_state.advanced_mode = config.feature_flags.advanced_mode_enabled

        self._container.register(AppState, app_state)

        notification_service = NotificationService()
        self._container.register(NotificationService, notification_service)

        task_service = TaskService()
        self._container.register(TaskService, task_service)

        # Register OperationManager for async operations
        operation_manager = OperationManager(parent=app)
        self._container.register(OperationManager, operation_manager)

        # Detect unclean shutdown from previous session
        crash_marker_path = self._crash_marker_path()
        if crash_marker_path.exists():
            from windows_control_center.ui.notifications.model import NotificationLevel

            app_state.last_clean_shutdown = False
            log.warning(
                "unclean_shutdown_detected",
                marker=str(crash_marker_path),
                correlation_id=self._correlation_id,
            )
            notification_service.post(
                level=NotificationLevel.WARNING,
                title="Previous session ended unexpectedly",
                message=(
                    "The application did not shut down cleanly. "
                    "Your settings have been preserved."
                ),
                module_origin="bootstrap",
                correlation_id=self._correlation_id,
            )
        else:
            app_state.last_clean_shutdown = True

        # Write crash marker (deleted on clean shutdown)
        try:
            crash_marker_path.parent.mkdir(parents=True, exist_ok=True)
            crash_marker_path.touch()
        except OSError as exc:
            log.warning("crash_marker_write_failed", error=str(exc))

        # Load persisted UI state
        ui_state_manager = UiStateManager(config_dir=self._config_dir)
        self._container.register(UiStateManager, ui_state_manager)
        ui_state = ui_state_manager.load()
        app_state.active_module_id = ui_state.active_module_id
        app_state.sidebar_collapsed = ui_state.sidebar_collapsed

        # Build navigation controller
        from windows_control_center.ui.navigation.controller import NavigationController
        from windows_control_center.ui.views.error_module_view import ErrorModuleView
        from windows_control_center.ui.views.home_view import HomeView
        from windows_control_center.ui.views.planned_module_view import PlannedModuleView
        from windows_control_center.ui.views.settings_view import SettingsView

        registry = self._container.resolve(ModuleRegistry)

        def _view_factory(desc: ModuleDescriptor) -> object:
            if desc.module_id == "home":
                return HomeView()
            if desc.module_id == "system_information":
                from windows_control_center.modules.system_information.view import (
                    SystemInformationView,
                )
                return SystemInformationView()
            if desc.module_id == "settings":
                logs_path = (
                    self._log_dir
                    if self._log_dir
                    else None
                )
                view = SettingsView(
                    current_theme=config.theme.mode,
                    start_minimized=config.ui.start_minimized,
                    confirm_exit_with_active_tasks=config.ui.confirm_exit_with_active_tasks,
                    log_level=config.logging.level,
                    logs_dir=logs_path,
                )
                view.settings_changed.connect(
                    lambda key, val, c=self._container: _on_settings_changed(c, key, val)
                )
                return view
            if desc.module_id == "installed_software":
                from windows_control_center.modules.installed_software.view import (
                    InstalledSoftwareView,
                )
                return InstalledSoftwareView()
            if desc.module_id == "winget":
                from windows_control_center.modules.winget.view import WingetView
                return WingetView()
            if desc.module_id == "windows_update":
                from windows_control_center.modules.windows_update.view import WindowsUpdateView
                return WindowsUpdateView()
            if desc.module_id == "services":
                from windows_control_center.modules.services.view import ServicesView
                operation_manager = self._container.resolve(OperationManager)
                return ServicesView(operation_manager=operation_manager)
            if desc.module_id == "startup":
                from windows_control_center.modules.startup.view import StartupView
                return StartupView()
            if desc.module_id == "task_manager":
                from windows_control_center.modules.task_manager.view import TaskManagerView
                return TaskManagerView()
            if desc.module_id == "drivers":
                from windows_control_center.modules.drivers.view import DriversView
                operation_manager = self._container.resolve(OperationManager)
                return DriversView(operation_manager=operation_manager)
            if desc.module_id == "network":
                from windows_control_center.modules.network.view import NetworkView
                operation_manager = self._container.resolve(OperationManager)
                return NetworkView(operation_manager=operation_manager)
            if desc.module_id == "security":
                from windows_control_center.modules.security.view import SecurityView
                return SecurityView()
            if desc.module_id == "registry_editor":
                from windows_control_center.modules.registry_editor.view import (
                    RegistryEditorView,
                )
                operation_manager = self._container.resolve(OperationManager)
                return RegistryEditorView(operation_manager=operation_manager)
            if desc.module_id == "backup":
                from windows_control_center.modules.backup.view import BackupView
                return BackupView()
            if desc.module_id == "cleanup":
                from windows_control_center.modules.cleanup.view import CleanupView
                return CleanupView()
            if desc.module_id == "tweaks":
                from windows_control_center.modules.tweaks.view import TweaksView
                return TweaksView()
            if desc.module_id == "ai_assistant":
                from windows_control_center.modules.ai_assistant.view import AIAssistantView
                return AIAssistantView()
            if desc.module_id == "system_deployment":
                from windows_control_center.modules.system_deployment.view import (
                    SystemDeploymentView,
                )
                return SystemDeploymentView()
            # Fallback for any future AVAILABLE module not yet handled here
            return PlannedModuleView(desc)

        def _planned_factory(desc: ModuleDescriptor) -> object:
            return PlannedModuleView(desc)

        def _error_factory(desc: ModuleDescriptor, correlation_id: str) -> object:
            return ErrorModuleView(desc, correlation_id)

        nav_controller = NavigationController(
            registry=registry,
            view_factory=_view_factory,
            planned_view_factory=_planned_factory,
            error_view_factory=_error_factory,
        )

        # Create main window (import kept local to defer Qt deps to Windows-only path)
        # mypy quirk: cannot resolve local imports inside deeply-nested closures;
        # checked clean when run directly — see phase_01_plan.md.
        from windows_control_center.ui.main_window import MainWindow

        window = MainWindow(
            app_state=app_state,
            notification_service=notification_service,
            task_service=task_service,
            nav_controller=nav_controller,
            confirm_exit_with_active_tasks=config.ui.confirm_exit_with_active_tasks,
        )

        # Restore window geometry
        geometry = ui_state_manager.decode_geometry(ui_state)
        state_bytes = ui_state_manager.decode_state(ui_state)
        window.restore_state(geometry, state_bytes)
        self._lifecycle = AppLifecycle.UI_STATE_RESTORED

        log.info("ui_state_restored", correlation_id=self._correlation_id)

        if config.ui.start_minimized:
            window.showMinimized()
        else:
            window.show()

        self._lifecycle = AppLifecycle.WINDOW_SHOWN
        self._lifecycle = AppLifecycle.RUNNING
        log.info("application_running", correlation_id=self._correlation_id)

        exit_code: int = app.exec()

        # ---- Clean shutdown ----
        self._lifecycle = AppLifecycle.SHUTTING_DOWN
        log.info("application_shutting_down", exit_code=exit_code)

        # Persist UI state
        geom_bytes, state_bytes_out = window.save_state()
        ui_state_manager.save(
            active_module_id=app_state.active_module_id,
            sidebar_collapsed=app_state.sidebar_collapsed,
            window_geometry=geom_bytes,
            window_state=state_bytes_out,
        )

        # Persist any settings changes made during the session
        # (handled via _on_settings_changed callback above)

        # Remove crash marker — signals clean shutdown
        try:
            if crash_marker_path.exists():
                crash_marker_path.unlink()
        except OSError as exc:
            log.warning("crash_marker_remove_failed", error=str(exc))

        log.info("application_stopped", exit_code=exit_code)
        self._lifecycle = AppLifecycle.STOPPED
        return exit_code

    def _crash_marker_path(self) -> Path:
        from windows_control_center.core.configuration.loader import _default_config_dir

        base = self._config_dir if self._config_dir is not None else _default_config_dir()
        return base / _CRASH_MARKER_FILENAME


# ---------------------------------------------------------------------------
# Settings persistence callback
# ---------------------------------------------------------------------------

def _on_settings_changed(container: DependencyContainer, key: str, value: object) -> None:
    """Persist a settings change triggered from the SettingsView."""
    import structlog as _sl

    log: Any = _sl.get_logger(__name__)
    try:
        config = container.resolve(AppConfig)
        loader = container.resolve(ConfigLoader)
        app_state = container.resolve(AppState)

        # Build a mutable dict from the current config
        data = config.model_dump()

        # Apply the change by dotted key
        parts = key.split(".")
        node = data
        for part in parts[:-1]:
            if part.startswith("_"):
                # Special internal keys (e.g. ui._reset_layout)
                break
            node = node[part]
        else:
            leaf = parts[-1]
            if not leaf.startswith("_"):
                node[leaf] = value

        if parts[-1] == "_reset_layout":
            # Reset UI state only — not the config
            ui_state_mgr = container.resolve(UiStateManager)
            ui_state_mgr.save(
                active_module_id="home",
                sidebar_collapsed=False,
                window_geometry=None,
                window_state=None,
            )
            app_state.active_module_id = "home"
            app_state.sidebar_collapsed = False
            log.info("ui_layout_reset")
            return

        new_config = AppConfig.model_validate(data)
        loader.save(new_config)

        # Re-register the updated config so future resolves get the new values
        # DependencyContainer doesn't support overwrite, so we use the loader as truth.
        # The in-memory config is not re-registered (it's immutable); settings take
        # effect on next launch unless they are applied immediately (theme).
        if key == "theme.mode":

            from windows_control_center.ui.theme import apply_theme

            apply_theme(value)  # type: ignore[arg-type]
            app_state.current_theme = value  # type: ignore[assignment]

        log.info("settings_persisted", key=key)
    except Exception as exc:  # noqa: BLE001
        log.error("settings_persist_failed", key=key, error=str(exc))


# ---------------------------------------------------------------------------
# Module registration
# ---------------------------------------------------------------------------

def _register_all_modules(registry: ModuleRegistry) -> None:
    """Register all planned modules. Modules not yet implemented are marked PLANNED."""
    descriptors = [
        ModuleDescriptor("home",             "Home",              icon_ref="🏠", nav_order=0),
        ModuleDescriptor("system_information","System Information",icon_ref="ℹ️", nav_order=1),
        ModuleDescriptor("services",         "Services",          icon_ref="⚙️", nav_order=2),
        ModuleDescriptor("startup",          "Startup Apps",      icon_ref="🚀", nav_order=3),
        ModuleDescriptor("task_manager",     "Task Manager",      icon_ref="📊", nav_order=4),
        ModuleDescriptor("installed_software","Installed Software",icon_ref="📦", nav_order=5),
        ModuleDescriptor("winget",           "Winget",            icon_ref="📥", nav_order=6),
        ModuleDescriptor("windows_update",   "Windows Update",    icon_ref="🔄", nav_order=7),
        ModuleDescriptor("drivers",          "Drivers",           icon_ref="🔧", nav_order=8),
        ModuleDescriptor("registry_editor",  "Registry",          icon_ref="🗂️", nav_order=9),
        ModuleDescriptor("cleanup",          "Cleanup",           icon_ref="🧹", nav_order=10),
        ModuleDescriptor("security",         "Security",          icon_ref="🔒", nav_order=11),
        ModuleDescriptor("network",          "Network",           icon_ref="🌐", nav_order=12),
        ModuleDescriptor("backup",           "Backup",            icon_ref="💾", nav_order=13),
        ModuleDescriptor("tweaks",           "Tweaks",            icon_ref="⚡", nav_order=14),
        ModuleDescriptor("ai_assistant",     "AI Assistant",      icon_ref="🤖", nav_order=15),
        ModuleDescriptor("system_deployment","System Deployment",icon_ref="🚀", nav_order=16),
        ModuleDescriptor("settings",         "Settings",          icon_ref="⚙️", nav_order=17),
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
