"""Main application window for Windows Control Center.

``MainWindow`` is the top-level ``QMainWindow``.  It hosts:

- ``NavigationSidebar`` (left panel)
- ``QStackedWidget`` (module content area)
- ``QStatusBar`` with ``TaskStatusBar`` and elevation indicator
- ``NotificationStack`` (overlaid bottom-right)
- Optional right panel (reserved for Phase 3+)

Lifecycle:
- Call ``restore_state()`` after construction but before ``show()``.
- ``closeEvent`` checks for active tasks and prompts when configured.
- ``save_state()`` is called from the bootstrap shutdown path.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

import structlog
from PySide6.QtCore import QByteArray, QEasingCurve, QPropertyAnimation
from PySide6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QMessageBox,
    QStackedWidget,
    QStatusBar,
    QWidget,
)

from windows_control_center import __app_name__
from windows_control_center.app.state import AppState
from windows_control_center.ui.navigation.controller import NavigationController
from windows_control_center.ui.navigation.sidebar import NavigationSidebar
from windows_control_center.ui.notifications.model import NotificationService
from windows_control_center.ui.notifications.widget import NotificationStack
from windows_control_center.ui.tasks.model import TaskService
from windows_control_center.ui.tasks.widget import TaskDrawer, TaskStatusBar

if TYPE_CHECKING:
    from PySide6.QtGui import QCloseEvent, QScreen

_log: Any = structlog.get_logger(__name__)

_MIN_WIDTH = 900
_MIN_HEIGHT = 600


class MainWindow(QMainWindow):
    """Top-level application window.

    Args:
        app_state: Mutable runtime state.
        notification_service: For the notification stack overlay.
        task_service: For the status-bar task indicator and task drawer.
        nav_controller: Drives sidebar and page content.
        confirm_exit_with_active_tasks: Whether to prompt before closing
            when background tasks are running.
    """

    def __init__(
        self,
        app_state: AppState,
        notification_service: NotificationService,
        task_service: TaskService,
        nav_controller: NavigationController,
        confirm_exit_with_active_tasks: bool = True,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self._app_state = app_state
        self._task_service = task_service
        self._nav_controller = nav_controller
        self._confirm_exit = confirm_exit_with_active_tasks

        self.setWindowTitle(__app_name__)
        self.setMinimumSize(_MIN_WIDTH, _MIN_HEIGHT)
        self.setAccessibleName("Windows Control Center main window")

        self._build_ui(app_state, notification_service, task_service, nav_controller)
        self._navigate_to(app_state.active_module_id)

    # ------------------------------------------------------------------
    # State persistence
    # ------------------------------------------------------------------

    def restore_state(
        self,
        geometry: bytes | None = None,
        state: bytes | None = None,
    ) -> None:
        """Restore window geometry and state from serialised bytes.

        Falls back to a sensible default position if data is absent or corrupt.
        """
        restored = False
        if geometry:
            try:
                restored = self.restoreGeometry(QByteArray(geometry))
            except Exception as exc:  # noqa: BLE001
                _log.warning("window_geometry_restore_failed", error=str(exc))

        if state:
            try:
                self.restoreState(QByteArray(state))
            except Exception as exc:  # noqa: BLE001
                _log.warning("window_state_restore_failed", error=str(exc))

        if not restored:
            self._apply_default_geometry()

        # Guard against off-screen position (multi-monitor safe)
        self._clamp_to_screen()

    def save_state(self) -> tuple[bytes, bytes]:
        """Return serialised window geometry and state as raw bytes."""
        geometry = bytes(self.saveGeometry().data())
        state = bytes(self.saveState().data())
        return geometry, state

    # ------------------------------------------------------------------
    # Navigation
    # ------------------------------------------------------------------

    def navigate_to(self, module_id: str) -> None:
        """Navigate to a module by ID, updating the sidebar and content area."""
        if not module_id:
            # Empty string is sent when sidebar toggle fires; update state only.
            self._app_state.sidebar_collapsed = self._sidebar.is_collapsed
            return
        self._navigate_to(module_id)

    def _navigate_to(self, module_id: str) -> None:
        try:
            view = self._nav_controller.navigate_to(module_id)
        except KeyError:
            _log.warning("navigate_to_unknown_module", module_id=module_id)
            return

        # Ensure the view is in the stacked widget
        if self._stack.indexOf(view) == -1:
            self._stack.addWidget(view)

        self._animate_page_transition(view)
        self._sidebar.select_module(module_id)
        self._app_state.active_module_id = module_id
        descriptor = self._nav_controller._registry.get(module_id)  # noqa: SLF001
        self.setWindowTitle(f"{__app_name__} — {descriptor.display_name}")
        _log.debug("navigated_to_module", module_id=module_id)

    # ------------------------------------------------------------------
    # UI construction
    # ------------------------------------------------------------------

    def _build_ui(
        self,
        app_state: AppState,
        notification_service: NotificationService,
        task_service: TaskService,
        nav_controller: NavigationController,
    ) -> None:
        # Central widget holds sidebar + content
        central = QWidget()
        self.setCentralWidget(central)

        h_layout = QHBoxLayout(central)
        h_layout.setContentsMargins(0, 0, 0, 0)
        h_layout.setSpacing(0)
        central.setStyleSheet(
            "QWidget { background: transparent; }"
            "QMainWindow { background: transparent; }"
        )

        # Navigation sidebar
        self._sidebar = NavigationSidebar(
            controller=nav_controller,
            collapsed=app_state.sidebar_collapsed,
        )
        self._sidebar.module_selected.connect(self.navigate_to)
        h_layout.addWidget(self._sidebar)

        # Vertical separator
        separator = QWidget()
        separator.setFixedWidth(1)
        separator.setAutoFillBackground(True)
        separator.setStyleSheet("background-color: palette(mid);")
        h_layout.addWidget(separator)

        # Main content stack
        self._stack = QStackedWidget()
        self._stack.setAccessibleName("Module content area")
        h_layout.addWidget(self._stack, stretch=1)

        # Status bar
        self._build_status_bar(task_service, app_state)

        # Notification overlay (parented to central so it overlays content)
        self._notification_stack = NotificationStack(notification_service, central)
        self._notification_stack.lower()

        # Task drawer (hidden by default)
        self._task_drawer = TaskDrawer(task_service, central)
        self._task_drawer.setVisible(False)
        self._task_drawer.setFixedWidth(300)

        self._task_status_bar_widget.open_drawer_requested.connect(
            self._toggle_task_drawer
        )

    def _build_status_bar(
        self, task_service: TaskService, app_state: AppState
    ) -> None:
        status_bar = QStatusBar()
        self.setStatusBar(status_bar)

        self._task_status_bar_widget = TaskStatusBar(task_service)
        status_bar.addWidget(self._task_status_bar_widget)

        # Elevation indicator
        if app_state.is_elevated:
            elevated_lbl = QLabel("🛡 Administrator")
            elevated_lbl.setAccessibleName("Administrator privileges indicator")
            elevated_lbl.setToolTip("The application is running with administrator privileges.")
            status_bar.addPermanentWidget(elevated_lbl)

        ready_lbl = QLabel("Ready")
        ready_lbl.setAccessibleName("Application status")
        status_bar.addPermanentWidget(ready_lbl)

    # ------------------------------------------------------------------
    # Task drawer
    # ------------------------------------------------------------------

    def _toggle_task_drawer(self) -> None:
        visible = not self._task_drawer.isVisible()
        self._task_drawer.setVisible(True)
        self._reposition_task_drawer()
        self._task_drawer.raise_()
        if visible:
            self._task_drawer.setWindowOpacity(0.0)
            self._animate_overlay(self._task_drawer, 0.0, 1.0)
        else:
            self._animate_overlay(self._task_drawer, 1.0, 0.0, hide_on_finish=True)

    def _animate_page_transition(self, target_view: QWidget) -> None:
        current = self._stack.currentWidget()
        if current is None or current is target_view:
            self._stack.setCurrentWidget(target_view)
            return

        target_view.setWindowOpacity(0.0)
        self._stack.setCurrentWidget(target_view)
        animation = QPropertyAnimation(target_view, b"windowOpacity")
        animation.setDuration(180)
        animation.setStartValue(0.0)
        animation.setEndValue(1.0)
        animation.setEasingCurve(QEasingCurve.Type.OutCubic)
        animation.start()

    def _animate_overlay(
        self,
        widget: QWidget,
        start: float,
        end: float,
        *,
        hide_on_finish: bool = False,
    ) -> None:
        widget.setWindowOpacity(start)
        animation = QPropertyAnimation(widget, b"windowOpacity")
        animation.setDuration(180)
        animation.setStartValue(start)
        animation.setEndValue(end)
        animation.setEasingCurve(QEasingCurve.Type.OutCubic)
        if hide_on_finish:
            animation.finished.connect(lambda: widget.setVisible(False))
        animation.start()

    def _reposition_task_drawer(self) -> None:
        central = self.centralWidget()
        if central is None:
            return
        drawer_width = self._task_drawer.width()
        drawer_height = central.height()
        x = central.width() - drawer_width
        y = 0
        self._task_drawer.setGeometry(x, y, drawer_width, drawer_height)

    # ------------------------------------------------------------------
    # Close event
    # ------------------------------------------------------------------

    def closeEvent(self, event: QCloseEvent) -> None:  # noqa: N802
        """Prompt before closing if background tasks are active."""
        if self._confirm_exit and self._task_service.active_count() > 0:
            count = self._task_service.active_count()
            reply = QMessageBox.question(
                self,
                "Active Background Tasks",
                f"There {'is' if count == 1 else 'are'} {count} background "
                f"task{'s' if count != 1 else ''} still running.\n\n"
                "Closing now may interrupt these tasks. Are you sure you want to exit?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No,
            )
            if reply != QMessageBox.StandardButton.Yes:
                event.ignore()
                return

        _log.info("main_window_closing")
        event.accept()

    def resizeEvent(self, event: Any) -> None:  # noqa: N802
        super().resizeEvent(event)
        # Keep notification stack and task drawer positioned correctly
        self._position_overlays()

    def _position_overlays(self) -> None:
        central = self.centralWidget()
        if central is None:
            return
        margin = 12
        stack_w = self._notification_stack.width()
        stack_h = min(self._notification_stack.sizeHint().height(), central.height() - 2 * margin)
        x = central.width() - stack_w - margin
        y = central.height() - stack_h - margin
        self._notification_stack.setGeometry(x, y, stack_w, max(stack_h, 0))

        if self._task_drawer.isVisible():
            self._reposition_task_drawer()

    # ------------------------------------------------------------------
    # Geometry helpers
    # ------------------------------------------------------------------

    def _apply_default_geometry(self) -> None:
        """Centre the window on the primary screen at a sensible size."""
        from PySide6.QtWidgets import QApplication

        screen: QScreen | None = QApplication.primaryScreen()
        if screen is None:
            self.resize(_MIN_WIDTH, _MIN_HEIGHT)
            return

        available = screen.availableGeometry()
        w = min(1280, available.width() - 80)
        h = min(800, available.height() - 80)
        self.resize(w, h)
        x = available.x() + (available.width() - w) // 2
        y = available.y() + (available.height() - h) // 2
        self.move(x, y)

    def _clamp_to_screen(self) -> None:
        """Ensure the window is at least partially visible on the current screen."""
        from PySide6.QtWidgets import QApplication

        screen = QApplication.primaryScreen()
        if screen is None:
            return

        available = screen.availableGeometry()
        geom = self.frameGeometry()

        # Clamp position so at least top-left 100×100 is visible
        x = max(available.left(), min(geom.x(), available.right() - 100))
        y = max(available.top(), min(geom.y(), available.bottom() - 100))
        if x != geom.x() or y != geom.y():
            self.move(x, y)
