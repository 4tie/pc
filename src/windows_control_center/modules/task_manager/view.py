"""Task Manager module — View for process management."""

from __future__ import annotations

from typing import Any

import structlog
from PySide6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from windows_control_center.core.operations.model import RiskLevel
from windows_control_center.modules.task_manager.viewmodel import TaskManagerViewModel
from windows_control_center.ui.design.tokens import FontSize, Spacing
from windows_control_center.ui.tables.sortable_table import SortableTable
from windows_control_center.ui.widgets.confirmation_dialog import ConfirmationDialog
from windows_control_center.ui.widgets.filter_bar import SearchField
from windows_control_center.ui.widgets.page_header import PageHeader

_log: Any = structlog.get_logger(__name__)

_COLUMNS = ["PID", "Name", "CPU %", "Memory (MB)", "Status", "User", "Command"]


class TaskManagerView(QWidget):
    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setAccessibleName("Task Manager")
        self._vm = TaskManagerViewModel()
        self._build_ui()
        self._refresh()

    def _build_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(Spacing.XXL, Spacing.XL, Spacing.XXL, Spacing.XL)
        layout.setSpacing(Spacing.MD)

        self._header = PageHeader(
            title="Task Manager",
            subtitle="View and manage running processes",
            show_refresh=True,
        )
        self._header.refresh_requested.connect(self._refresh)
        layout.addWidget(self._header)

        filter_row = QHBoxLayout()
        filter_row.setSpacing(Spacing.SM)
        self._search = SearchField(placeholder="Filter processes...")
        self._search.text_changed.connect(self._on_filter)
        filter_row.addWidget(self._search, stretch=1)
        layout.addLayout(filter_row)

        self._table = SortableTable(columns=_COLUMNS)
        self._table.setAccessibleName("Process list")
        layout.addWidget(self._table, stretch=1)

        btn_row = QHBoxLayout()
        btn_row.setSpacing(Spacing.SM)

        self._terminate_btn = QPushButton("Terminate")
        self._terminate_btn.setAccessibleName("Terminate selected process")
        self._terminate_btn.setEnabled(False)
        self._terminate_btn.clicked.connect(self._on_terminate)
        btn_row.addWidget(self._terminate_btn)

        btn_row.addStretch()
        layout.addLayout(btn_row)

        self._status_label = QLabel()
        self._status_label.setAccessibleName("Process status")
        sf = self._status_label.font()
        sf.setPointSize(FontSize.CAPTION)
        self._status_label.setFont(sf)
        layout.addWidget(self._status_label)

        self._table.row_selected.connect(self._on_selection_changed)

    def _refresh(self) -> None:
        try:
            processes = self._vm.load_processes()
            self._populate_table(processes)
        except Exception as exc:
            _log.error("processes_load_failed", error=str(exc))
            self._status_label.setText(f"Error loading processes: {exc}")

    def _populate_table(self, processes: Any) -> None:
        rows = [
            [
                str(p.pid),
                p.name,
                f"{p.cpu_percent:.1f}",
                f"{p.memory_mb:.1f}",
                p.status,
                p.username,
                p.command_line[:80],
            ]
            for p in processes
        ]
        self._table.set_data(rows)
        self._status_label.setText(f"{len(processes)} processes loaded")

    def _on_filter(self, text: str) -> None:
        filtered = self._vm.set_filter(text)
        self._populate_table(filtered)

    def _on_selection_changed(self, row: int) -> None:
        self._terminate_btn.setEnabled(True)

    def _on_terminate(self) -> None:
        row = self._table.get_selected_row()
        if row is None:
            return
        data = self._table.get_row(row)
        if not data:
            return
        pid = int(data[0])
        name = data[1]
        confirmed = ConfirmationDialog.confirm(
            self,
            title="Terminate Process",
            message=f"Terminate process '{name}' (PID {pid})?\n\nThis may cause data loss.",
            risk_level=RiskLevel.HIGH.value,
            confirm_text="Terminate",
        )
        if confirmed:
            result = self._vm.terminate_process(pid)
            self._status_label.setText(result.message)
            self._refresh()
