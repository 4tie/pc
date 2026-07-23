"""Startup module — View for startup item management."""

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
from windows_control_center.modules.startup.viewmodel import StartupViewModel
from windows_control_center.ui.design.tokens import FontSize, Spacing
from windows_control_center.ui.tables.sortable_table import SortableTable
from windows_control_center.ui.widgets.confirmation_dialog import ConfirmationDialog
from windows_control_center.ui.widgets.filter_bar import SearchField
from windows_control_center.ui.widgets.page_header import PageHeader

_log: Any = structlog.get_logger(__name__)

_COLUMNS = ["Name", "Location", "Enabled", "Command"]


class StartupView(QWidget):
    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setAccessibleName("Startup")
        self._vm = StartupViewModel()
        self._build_ui()
        self._refresh()

    def _build_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(Spacing.XXL, Spacing.XL, Spacing.XXL, Spacing.XL)
        layout.setSpacing(Spacing.MD)

        self._header = PageHeader(
            title="Startup Applications",
            subtitle="Manage items that start with Windows",
            show_refresh=True,
        )
        self._header.refresh_requested.connect(self._refresh)
        layout.addWidget(self._header)

        filter_row = QHBoxLayout()
        filter_row.setSpacing(Spacing.SM)
        self._search = SearchField(placeholder="Filter startup items...")
        self._search.text_changed.connect(self._on_filter)
        filter_row.addWidget(self._search, stretch=1)
        layout.addLayout(filter_row)

        self._table = SortableTable(columns=_COLUMNS)
        self._table.setAccessibleName("Startup items list")
        layout.addWidget(self._table, stretch=1)

        btn_row = QHBoxLayout()
        btn_row.setSpacing(Spacing.SM)

        self._toggle_btn = QPushButton("Toggle")
        self._toggle_btn.setAccessibleName("Toggle selected startup item")
        self._toggle_btn.setEnabled(False)
        self._toggle_btn.clicked.connect(self._on_toggle)
        btn_row.addWidget(self._toggle_btn)

        btn_row.addStretch()
        layout.addLayout(btn_row)

        self._status_label = QLabel()
        self._status_label.setAccessibleName("Startup status")
        sf = self._status_label.font()
        sf.setPointSize(FontSize.CAPTION)
        self._status_label.setFont(sf)
        layout.addWidget(self._status_label)

        self._table.row_selected.connect(self._on_selection_changed)

    def _refresh(self) -> None:
        try:
            items = self._vm.load_items()
            self._populate_table(items)
        except Exception as exc:
            _log.error("startup_load_failed", error=str(exc))
            self._status_label.setText(f"Error loading startup items: {exc}")

    def _populate_table(self, items: Any) -> None:
        rows = [
            [i.name, i.location, "Yes" if i.enabled else "No", i.command]
            for i in items
        ]
        self._table.set_data(rows)
        self._status_label.setText(f"{len(items)} startup items loaded")

    def _on_filter(self, text: str) -> None:
        filtered = self._vm.set_filter(text)
        self._populate_table(filtered)

    def _on_selection_changed(self, row: int) -> None:
        self._toggle_btn.setEnabled(True)

    def _on_toggle(self) -> None:
        row = self._table.get_selected_row()
        if row is None:
            return
        data = self._table.get_row(row)
        if not data:
            return
        name = data[0]
        enabled = data[2] == "Yes"
        action = "Disable" if enabled else "Enable"
        confirmed = ConfirmationDialog.confirm(
            self,
            title=f"{action} Startup Item",
            message=f"{action} startup item '{name}'?",
            risk_level=RiskLevel.MODERATE.value,
            confirm_text=action,
        )
        if confirmed:
            result = self._vm.disable_item(name) if enabled else self._vm.enable_item(name)
            self._status_label.setText(result.message)
            self._refresh()
