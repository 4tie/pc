"""Winget module — View for package management via winget CLI."""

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
from windows_control_center.modules.winget.viewmodel import WingetViewModel
from windows_control_center.ui.design.tokens import ControlHeight, FontSize, Spacing
from windows_control_center.ui.tables.sortable_table import SortableTable
from windows_control_center.ui.widgets.confirmation_dialog import ConfirmationDialog
from windows_control_center.ui.widgets.filter_bar import SearchField
from windows_control_center.ui.widgets.page_header import PageHeader

_log: Any = structlog.get_logger(__name__)

_COLUMNS = ["ID", "Name", "Version", "Available", "Source"]


class WingetView(QWidget):
    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setAccessibleName("Winget")
        self._vm = WingetViewModel()
        self._status_label: QLabel
        self._build_ui()

    def _build_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(Spacing.XXL, Spacing.XL, Spacing.XXL, Spacing.XL)
        layout.setSpacing(Spacing.MD)

        self._header = PageHeader(
            title="Winget Package Manager",
            subtitle="Search and install software packages from Microsoft Store and other sources",
            show_refresh=False,
        )
        layout.addWidget(self._header)

        # Search and filter section
        filter_row = QHBoxLayout()
        filter_row.setSpacing(Spacing.SM)
        self._search = SearchField(placeholder="Search for packages to install...")
        self._search.text_changed.connect(self._on_search)
        filter_row.addWidget(self._search, stretch=1)
        layout.addLayout(filter_row)

        # Package table
        self._table = SortableTable(columns=_COLUMNS)
        self._table.setAccessibleName("Winget packages list")
        layout.addWidget(self._table, stretch=1)

        # Action buttons
        btn_row = QHBoxLayout()
        btn_row.setSpacing(Spacing.SM)

        self._install_btn = QPushButton("Install")
        self._install_btn.setAccessibleName("Install selected package")
        self._install_btn.setEnabled(False)
        self._install_btn.setFixedHeight(ControlHeight.LG)
        self._install_btn.clicked.connect(self._on_install)
        btn_row.addWidget(self._install_btn)

        btn_row.addStretch()
        layout.addLayout(btn_row)

        # Status label
        self._status_label = QLabel()
        self._status_label.setAccessibleName("Winget status")
        slf = self._status_label.font()
        slf.setPointSize(FontSize.CAPTION)
        self._status_label.setFont(slf)
        self._status_label.setText("Type at least 2 characters to search")
        layout.addWidget(self._status_label)

        self._table.row_selected.connect(self._on_selection_changed)

    def _on_search(self, text: str) -> None:
        """Handle search text change."""
        if text and len(text) >= 2:
            try:
                packages = self._vm.search(text)
                self._populate_table(packages)
                self._status_label.setText(f"Found {len(packages)} packages")
            except Exception as exc:
                _log.error("winget_search_failed", error=str(exc))
                self._status_label.setText(f"Error searching: {exc}")
        else:
            self._table.set_data([])
            self._status_label.setText("Type at least 2 characters to search")

    def _populate_table(self, packages: Any) -> None:
        rows = [
            [p.id, p.name, p.version, p.available_version, p.source]
            for p in packages
        ]
        self._table.set_data(rows)

    def _on_selection_changed(self, row: int) -> None:
        self._install_btn.setEnabled(True)

    def _on_install(self) -> None:
        """Handle install button click."""
        row = self._table.get_selected_row()
        if row is None:
            return
        data = self._table.get_row(row)
        if not data:
            return
        package_id = data[0]
        package_name = data[1]
        confirmed = ConfirmationDialog.confirm(
            self,
            title="Install Package",
            message=f"Install '{package_name}' ({package_id}) via Winget?",
            risk_level=RiskLevel.MODERATE.value,
            confirm_text="Install",
        )
        if confirmed:
            result = self._vm.install(package_id)
            self._status_label.setText(result.message)
            # Clear table after successful install
            if result.succeeded:
                self._table.set_data([])
                self._install_btn.setEnabled(False)
