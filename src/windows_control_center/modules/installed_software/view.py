"""Installed Software module — View for querying installed programs."""

from __future__ import annotations

from typing import Any

import structlog
from PySide6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QVBoxLayout,
    QWidget,
)

from windows_control_center.modules.installed_software.viewmodel import InstalledSoftwareViewModel
from windows_control_center.ui.design.tokens import FontSize, Spacing
from windows_control_center.ui.tables.sortable_table import SortableTable
from windows_control_center.ui.widgets.filter_bar import SearchField
from windows_control_center.ui.widgets.page_header import PageHeader

_log: Any = structlog.get_logger(__name__)

_COLUMNS = ["Name", "Version", "Publisher", "Install Date"]


class InstalledSoftwareView(QWidget):
    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setAccessibleName("Installed Software")
        self._vm = InstalledSoftwareViewModel()
        self._build_ui()
        self._refresh()

    def _build_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(Spacing.XXL, Spacing.XL, Spacing.XXL, Spacing.XL)
        layout.setSpacing(Spacing.MD)

        self._header = PageHeader(
            title="Installed Software",
            subtitle="View programs installed on this system",
            show_refresh=True,
        )
        self._header.refresh_requested.connect(self._refresh)
        layout.addWidget(self._header)

        filter_row = QHBoxLayout()
        filter_row.setSpacing(Spacing.SM)
        self._search = SearchField(placeholder="Filter software...")
        self._search.text_changed.connect(self._on_filter)
        filter_row.addWidget(self._search, stretch=1)
        layout.addLayout(filter_row)

        self._table = SortableTable(columns=_COLUMNS)
        self._table.setAccessibleName("Installed software list")
        layout.addWidget(self._table, stretch=1)

        self._status_label = QLabel()
        self._status_label.setAccessibleName("Installed software status")
        sf = self._status_label.font()
        sf.setPointSize(FontSize.CAPTION)
        self._status_label.setFont(sf)
        layout.addWidget(self._status_label)

    def _refresh(self) -> None:
        try:
            items = self._vm.load_software()
            self._populate_table(items)
        except Exception as exc:
            _log.error("installed_software_load_failed", error=str(exc))
            self._status_label.setText(f"Error loading installed software: {exc}")

    def _populate_table(self, items: Any) -> None:
        rows = [
            [s.name, s.version, s.publisher, s.install_date]
            for s in items
        ]
        self._table.set_data(rows)
        self._status_label.setText(f"{len(items)} programs loaded")

    def _on_filter(self, text: str) -> None:
        filtered = self._vm.set_filter(text)
        self._populate_table(filtered)
