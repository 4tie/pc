"""UI tests for shutdown behaviour."""

from __future__ import annotations

import pytest

from windows_control_center.app.state import AppState
from windows_control_center.modules.registry import ModuleDescriptor, ModuleRegistry
from windows_control_center.ui.navigation.controller import NavigationController
from windows_control_center.ui.notifications.model import NotificationService
from windows_control_center.ui.tasks.model import TaskService
from windows_control_center.ui.views.error_module_view import ErrorModuleView
from windows_control_center.ui.views.home_view import HomeView
from windows_control_center.ui.views.planned_module_view import PlannedModuleView


def _make_window(confirm_exit: bool = True) -> object:
    from windows_control_center.ui.main_window import MainWindow

    reg = ModuleRegistry()
    reg.register(ModuleDescriptor("home", "Home", nav_order=0))
    reg.lock()

    ctrl = NavigationController(
        registry=reg,
        view_factory=lambda d: HomeView(),
        planned_view_factory=lambda d: PlannedModuleView(d),
        error_view_factory=lambda d, cid: ErrorModuleView(d, cid),
    )

    task_svc = TaskService()
    return (
        MainWindow(
            app_state=AppState(),
            notification_service=NotificationService(),
            task_service=task_svc,
            nav_controller=ctrl,
            confirm_exit_with_active_tasks=confirm_exit,
        ),
        task_svc,
    )


@pytest.mark.ui
class TestShutdownBehaviour:
    def test_close_event_accepted_when_no_tasks(self, qtbot: object) -> None:
        from PySide6.QtGui import QCloseEvent

        window, _ = _make_window()
        event = QCloseEvent()
        window.closeEvent(event)  # type: ignore[attr-defined]
        assert event.isAccepted()

    def test_close_event_accepted_confirm_off_even_with_tasks(
        self, qtbot: object
    ) -> None:
        from PySide6.QtGui import QCloseEvent

        window, task_svc = _make_window(confirm_exit=False)
        task_svc.submit(name="Running task", module="m")
        event = QCloseEvent()
        window.closeEvent(event)  # type: ignore[attr-defined]
        # confirm_exit_with_active_tasks=False → accepted without dialog
        assert event.isAccepted()

    def test_save_state_returns_valid_bytes(self, qtbot: object) -> None:
        window, _ = _make_window()
        geom, state = window.save_state()  # type: ignore[attr-defined]
        assert isinstance(geom, bytes)
        assert isinstance(state, bytes)
        assert len(geom) > 0
        assert len(state) > 0
