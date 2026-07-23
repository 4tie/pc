"""UI tests for MainWindow."""

from __future__ import annotations

import pytest

from windows_control_center.app.state import AppState
from windows_control_center.modules.registry import ModuleDescriptor, ModuleRegistry
from windows_control_center.ui.navigation.controller import NavigationController
from windows_control_center.ui.notifications.model import NotificationService
from windows_control_center.ui.tasks.model import TaskService


def _make_nav_controller() -> NavigationController:
    reg = ModuleRegistry()
    reg.register(ModuleDescriptor("home", "Home", nav_order=0))
    reg.register(ModuleDescriptor("settings", "Settings", nav_order=1))
    reg.lock()

    from windows_control_center.ui.views.error_module_view import ErrorModuleView
    from windows_control_center.ui.views.home_view import HomeView
    from windows_control_center.ui.views.planned_module_view import PlannedModuleView

    return NavigationController(
        registry=reg,
        view_factory=lambda d: HomeView() if d.module_id == "home" else PlannedModuleView(d),
        planned_view_factory=lambda d: PlannedModuleView(d),
        error_view_factory=lambda d, cid: ErrorModuleView(d, cid),
    )


@pytest.mark.ui
class TestMainWindowCreation:
    def test_window_creates_without_error(self, qtbot: object) -> None:
        from windows_control_center.ui.main_window import MainWindow

        window = MainWindow(
            app_state=AppState(),
            notification_service=NotificationService(),
            task_service=TaskService(),
            nav_controller=_make_nav_controller(),
        )
        assert window is not None
        window.close()

    def test_minimum_size(self, qtbot: object) -> None:
        from windows_control_center.ui.main_window import MainWindow

        window = MainWindow(
            app_state=AppState(),
            notification_service=NotificationService(),
            task_service=TaskService(),
            nav_controller=_make_nav_controller(),
        )
        assert window.minimumWidth() >= 900
        assert window.minimumHeight() >= 600
        window.close()

    def test_window_title_contains_app_name(self, qtbot: object) -> None:
        from windows_control_center import __app_name__
        from windows_control_center.ui.main_window import MainWindow

        window = MainWindow(
            app_state=AppState(),
            notification_service=NotificationService(),
            task_service=TaskService(),
            nav_controller=_make_nav_controller(),
        )
        assert __app_name__ in window.windowTitle()
        window.close()

    def test_close_without_tasks_accepts(self, qtbot: object) -> None:
        from PySide6.QtGui import QCloseEvent

        from windows_control_center.ui.main_window import MainWindow

        window = MainWindow(
            app_state=AppState(),
            notification_service=NotificationService(),
            task_service=TaskService(),
            nav_controller=_make_nav_controller(),
            confirm_exit_with_active_tasks=True,
        )
        event = QCloseEvent()
        window.closeEvent(event)
        assert event.isAccepted()

    def test_restore_state_with_none_does_not_crash(self, qtbot: object) -> None:
        from windows_control_center.ui.main_window import MainWindow

        window = MainWindow(
            app_state=AppState(),
            notification_service=NotificationService(),
            task_service=TaskService(),
            nav_controller=_make_nav_controller(),
        )
        window.restore_state(None, None)  # must not raise
        window.close()

    def test_save_state_returns_bytes(self, qtbot: object) -> None:
        from windows_control_center.ui.main_window import MainWindow

        window = MainWindow(
            app_state=AppState(),
            notification_service=NotificationService(),
            task_service=TaskService(),
            nav_controller=_make_nav_controller(),
        )
        geom, state = window.save_state()
        assert isinstance(geom, bytes)
        assert isinstance(state, bytes)
        window.close()
