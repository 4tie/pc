"""Windows Update module — View for querying and installing updates."""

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
from windows_control_center.modules.windows_update.viewmodel import WindowsUpdateViewModel
from windows_control_center.ui.design.tokens import FontSize, Spacing
from windows_control_center.ui.tables.sortable_table import SortableTable
from windows_control_center.ui.widgets.confirmation_dialog import ConfirmationDialog
from windows_control_center.ui.widgets.filter_bar import SearchField
from windows_control_center.ui.widgets.page_header import PageHeader

_log: Any = structlog.get_logger(__name__)

_COLUMNS = ["KB Article", "Title", "Severity", "Status", "Date"]


class WindowsUpdateView(QWidget):
    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setAccessibleName("Windows Update")
        self._vm = WindowsUpdateViewModel()
        self._build_ui()
        self._refresh()

    def _build_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(Spacing.XXL, Spacing.XL, Spacing.XXL, Spacing.XL)
        layout.setSpacing(Spacing.MD)

        self._header = PageHeader(
            title="Windows Update",
            subtitle="View and install Windows updates",
            show_refresh=True,
        )
        self._header.refresh_requested.connect(self._refresh)
        layout.addWidget(self._header)

        filter_row = QHBoxLayout()
        filter_row.setSpacing(Spacing.SM)
        self._search = SearchField(placeholder="Filter updates...")
        self._search.text_changed.connect(self._on_filter)
        filter_row.addWidget(self._search, stretch=1)
        layout.addLayout(filter_row)

        self._table = SortableTable(columns=_COLUMNS)
        self._table.setAccessibleName("Windows updates list")
        layout.addWidget(self._table, stretch=1)

        btn_row = QHBoxLayout()
        btn_row.setSpacing(Spacing.SM)

        self._install_btn = QPushButton("Install")
        self._install_btn.setAccessibleName("Install selected update")
        self._install_btn.setEnabled(False)
        self._install_btn.clicked.connect(self._on_install)
        btn_row.addWidget(self._install_btn)

        btn_row.addStretch()
        layout.addLayout(btn_row)

        self._status_label = QLabel()
        self._status_label.setAccessibleName("Windows Update status")
        sf = self._status_label.font()
        sf.setPointSize(FontSize.CAPTION)
        self._status_label.setFont(sf)
        layout.addWidget(self._status_label)

        self._table.row_selected.connect(self._on_selection_changed)

    def _refresh(self) -> None:
        try:
            updates = self._vm.load_updates()
            self._populate_table(updates)
        except Exception as exc:
            _log.error("windows_update_load_failed", error=str(exc))
            self._status_label.setText(f"Error loading updates: {exc}")

    def _populate_table(self, updates: Any) -> None:
        rows = [
            [u.kb_article, u.title, u.severity, u.status, u.download_size]
            for u in updates
        ]
        self._table.set_data(rows)
        self._status_label.setText(f"{len(updates)} updates loaded")

    def _on_filter(self, text: str) -> None:
        filtered = self._vm.set_filter(text)
        self._populate_table(filtered)

    def _on_selection_changed(self, row: int) -> None:
        self._install_btn.setEnabled(True)

    def _on_install(self) -> None:
        row = self._table.get_selected_row()
        if row is None:
            return
        data = self._table.get_row(row)
        if not data:
            return
        kb = data[0]
        title = data[1]
        confirmed = ConfirmationDialog.confirm(
            self,
            title="Install Windows Update",
            message=f"Install update '{title}' ({kb})?\n\nA restart may be required.",
            risk_level=RiskLevel.HIGH.value,
            confirm_text="Install",
        )
        if confirmed:
            result = self._vm.install_update(kb)
            self._status_label.setText(result.message)
            self._refresh()
