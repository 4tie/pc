"""Backup module — View for restore point management."""

from __future__ import annotations

from typing import Any

import structlog
from PySide6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from windows_control_center.core.operations.model import RiskLevel
from windows_control_center.modules.backup.viewmodel import BackupViewModel
from windows_control_center.ui.design.tokens import FontSize, Spacing
from windows_control_center.ui.tables.sortable_table import SortableTable
from windows_control_center.ui.widgets.confirmation_dialog import ConfirmationDialog
from windows_control_center.ui.widgets.filter_bar import SearchField
from windows_control_center.ui.widgets.page_header import PageHeader

_log: Any = structlog.get_logger(__name__)

_COLUMNS = ["Sequence", "Description", "Created", "Type"]


class BackupView(QWidget):
    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setAccessibleName("Backup")
        self._vm = BackupViewModel()
        self._build_ui()
        self._refresh()

    def _build_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(Spacing.XXL, Spacing.XL, Spacing.XXL, Spacing.XL)
        layout.setSpacing(Spacing.MD)

        self._header = PageHeader(
            title="Backup & Restore Points",
            subtitle="Create and manage system restore points",
            show_refresh=True,
        )
        self._header.refresh_requested.connect(self._refresh)
        layout.addWidget(self._header)

        create_row = QHBoxLayout()
        create_row.setSpacing(Spacing.SM)
        self._create_input = QLineEdit()
        self._create_input.setAccessibleName("Restore point description")
        self._create_input.setPlaceholderText("Restore point description...")
        create_row.addWidget(self._create_input, stretch=1)

        self._create_btn = QPushButton("Create Restore Point")
        self._create_btn.setAccessibleName("Create a new restore point")
        self._create_btn.clicked.connect(self._on_create)
        create_row.addWidget(self._create_btn)
        layout.addLayout(create_row)

        filter_row = QHBoxLayout()
        filter_row.setSpacing(Spacing.SM)
        self._search = SearchField(placeholder="Filter restore points...")
        self._search.text_changed.connect(self._on_filter)
        filter_row.addWidget(self._search, stretch=1)
        layout.addLayout(filter_row)

        self._table = SortableTable(columns=_COLUMNS)
        self._table.setAccessibleName("Restore points list")
        layout.addWidget(self._table, stretch=1)

        btn_row = QHBoxLayout()
        btn_row.setSpacing(Spacing.SM)

        self._restore_btn = QPushButton("Restore")
        self._restore_btn.setAccessibleName("Restore to selected point")
        self._restore_btn.setEnabled(False)
        self._restore_btn.clicked.connect(self._on_restore)
        btn_row.addWidget(self._restore_btn)

        btn_row.addStretch()
        layout.addLayout(btn_row)

        self._status_label = QLabel()
        self._status_label.setAccessibleName("Backup status")
        sf = self._status_label.font()
        sf.setPointSize(FontSize.CAPTION)
        self._status_label.setFont(sf)
        layout.addWidget(self._status_label)

        self._table.row_selected.connect(self._on_selection_changed)

    def _refresh(self) -> None:
        try:
            points = self._vm.load_restore_points()
            self._populate_table(points)
        except Exception as exc:
            _log.error("backup_load_failed", error=str(exc))
            self._status_label.setText(f"Error loading restore points: {exc}")

    def _populate_table(self, points: Any) -> None:
        rows = [
            [str(p.sequence_number), p.description, p.creation_time, p.restore_type]
            for p in points
        ]
        self._table.set_data(rows)
        self._status_label.setText(f"{len(points)} restore points loaded")

    def _on_filter(self, text: str) -> None:
        filtered = self._vm.set_filter(text)
        self._populate_table(filtered)

    def _on_selection_changed(self, row: int) -> None:
        self._restore_btn.setEnabled(True)

    def _on_create(self) -> None:
        desc = self._create_input.text().strip()
        if not desc:
            self._status_label.setText("Please enter a description")
            return
        confirmed = ConfirmationDialog.confirm(
            self,
            title="Create Restore Point",
            message=f"Create a restore point named '{desc}'?\n\n"
                    "This may take a few minutes.",
            risk_level=RiskLevel.MODERATE.value,
            confirm_text="Create",
        )
        if confirmed:
            result = self._vm.create_restore_point(desc)
            self._status_label.setText(result.message)
            self._create_input.clear()
            self._refresh()

    def _on_restore(self) -> None:
        row = self._table.get_selected_row()
        if row is None:
            return
        data = self._table.get_row(row)
        if not data:
            return
        seq = int(data[0])
        desc = data[1]
        confirmed = ConfirmationDialog.confirm(
            self,
            title="Restore System",
            message=f"Restore system to point #{seq} ('{desc}')?\n\n"
                    "This will restart the computer and cannot be undone.",
            risk_level=RiskLevel.CRITICAL.value,
            confirm_text="Restore",
        )
        if confirmed:
            result = self._vm.restore_to_point(seq)
            self._status_label.setText(result.message)
