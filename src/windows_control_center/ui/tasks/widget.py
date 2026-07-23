"""Background task UI widgets for Windows Control Center.

``TaskStatusBar`` is a compact indicator for the status bar showing how
many tasks are running.  Clicking it opens the ``TaskDrawer``.

``TaskDrawer`` is a panel listing all tasks with progress bars and cancel
buttons.  It is embedded inside the main window layout and toggled by the
status bar button.
"""

from __future__ import annotations

from typing import Any

import structlog
from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QProgressBar,
    QPushButton,
    QScrollArea,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)

from windows_control_center.ui.tasks.model import BackgroundTaskRecord, TaskService

_log: Any = structlog.get_logger(__name__)


class TaskStatusBar(QWidget):
    """Compact task-count indicator for the status bar.

    Shows "No tasks" when idle or "N task(s) running" when active.
    Clicking requests that the task drawer opens.
    """

    open_drawer_requested = Signal()

    def __init__(
        self, task_service: TaskService, parent: QWidget | None = None
    ) -> None:
        super().__init__(parent)
        self._service = task_service
        self.setAccessibleName("Background tasks indicator")

        layout = QHBoxLayout(self)
        layout.setContentsMargins(4, 0, 4, 0)
        layout.setSpacing(4)

        self._label = QLabel("No tasks")
        self._label.setAccessibleName("Running task count")

        self._details_btn = QPushButton("Details")
        self._details_btn.setFlat(True)
        self._details_btn.setAccessibleName("Show background task details")
        self._details_btn.setToolTip("Show all background tasks")
        self._details_btn.clicked.connect(self.open_drawer_requested)
        self._details_btn.setVisible(False)

        layout.addWidget(self._label)
        layout.addWidget(self._details_btn)

        self._service.add_change_listener(self._refresh)
        self._refresh()

    def _refresh(self) -> None:
        count = self._service.active_count()
        if count == 0:
            self._label.setText("No tasks")
            self._details_btn.setVisible(False)
        else:
            self._label.setText(f"{count} task{'s' if count != 1 else ''} running")
            self._details_btn.setVisible(True)


class _TaskRow(QFrame):
    """Single row in the task drawer representing one background task."""

    cancel_requested = Signal(str)  # task_id

    def __init__(self, record: BackgroundTaskRecord, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._task_id = record.task_id
        self.setFrameShape(QFrame.Shape.StyledPanel)
        self.setAccessibleName(f"Task: {record.name}")
        self._build_ui(record)

    def _build_ui(self, r: BackgroundTaskRecord) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 8, 10, 8)
        layout.setSpacing(4)

        header = QHBoxLayout()
        name_lbl = QLabel(f"<b>{r.name}</b>")
        name_lbl.setAccessibleName(f"Task name: {r.name}")
        header.addWidget(name_lbl, stretch=1)

        status_lbl = QLabel(r.status.name.title())
        status_lbl.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        status_lbl.setAccessibleName(f"Task status: {r.status.name}")
        header.addWidget(status_lbl)
        layout.addLayout(header)

        module_lbl = QLabel(f"Module: {r.module}")
        module_font = module_lbl.font()
        module_font.setPointSize(8)
        module_lbl.setFont(module_font)
        module_lbl.setAccessibleName(f"Task module: {r.module}")
        layout.addWidget(module_lbl)

        if r.is_active():
            bar = QProgressBar()
            bar.setAccessibleName(f"Task progress for {r.name}")
            if r.progress_pct < 0:
                bar.setMinimum(0)
                bar.setMaximum(0)  # indeterminate
            else:
                bar.setMinimum(0)
                bar.setMaximum(100)
                bar.setValue(r.progress_pct)
            layout.addWidget(bar)

        if r.error_detail:
            error_lbl = QLabel(f"Error: {r.error_detail}")
            error_lbl.setWordWrap(True)
            error_lbl.setAccessibleName("Task error detail")
            layout.addWidget(error_lbl)

        if r.supports_cancel and r.is_active():
            cancel_btn = QPushButton("Cancel")
            cancel_btn.setAccessibleName(f"Cancel task: {r.name}")
            cancel_btn.setSizePolicy(
                QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed
            )
            cancel_btn.clicked.connect(lambda: self.cancel_requested.emit(self._task_id))
            layout.addWidget(cancel_btn)

    def update_record(self, r: BackgroundTaskRecord) -> None:
        """Rebuild the row UI for an updated record."""
        # Clear and rebuild: simplest approach given infrequent updates.
        layout = self.layout()
        if layout is not None:
            while layout.count():
                item = layout.takeAt(0)
                if item is not None:
                    widget = item.widget()
                    if widget is not None:
                        widget.deleteLater()
        self._build_ui(r)


class TaskDrawer(QWidget):
    """Panel listing all background tasks with progress and cancel controls.

    Shown/hidden by the main window when the user clicks the status-bar
    task indicator.
    """

    def __init__(
        self, task_service: TaskService, parent: QWidget | None = None
    ) -> None:
        super().__init__(parent)
        self._service = task_service
        self._rows: dict[str, _TaskRow] = {}

        self.setAccessibleName("Background tasks panel")
        self.setMinimumWidth(280)

        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)

        header = QLabel("Background Tasks")
        header_font = header.font()
        header_font.setBold(True)
        header_font.setPointSize(11)
        header.setFont(header_font)
        header.setContentsMargins(12, 8, 12, 8)
        header.setAccessibleName("Background tasks panel title")
        outer.addWidget(header)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(scroll.Shape.NoFrame)
        outer.addWidget(scroll)

        self._container = QWidget()
        self._task_layout = QVBoxLayout(self._container)
        self._task_layout.setContentsMargins(8, 8, 8, 8)
        self._task_layout.setSpacing(6)
        self._task_layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        scroll.setWidget(self._container)

        self._empty_label = QLabel("No background tasks.")
        self._empty_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._empty_label.setAccessibleName("No tasks message")
        self._task_layout.addWidget(self._empty_label)

        self._service.add_change_listener(self._refresh)
        self._refresh()

    def _refresh(self) -> None:
        all_tasks = self._service.list_all()
        task_ids = {t.task_id for t in all_tasks}

        # Remove stale rows
        for tid in list(self._rows.keys()):
            if tid not in task_ids:
                row = self._rows.pop(tid)
                self._task_layout.removeWidget(row)
                row.deleteLater()

        # Add or update rows
        for record in all_tasks:
            if record.task_id in self._rows:
                self._rows[record.task_id].update_record(record)
            else:
                row = _TaskRow(record, self._container)
                row.cancel_requested.connect(self._service.cancel)
                self._rows[record.task_id] = row
                self._task_layout.addWidget(row)

        self._empty_label.setVisible(not bool(self._rows))
