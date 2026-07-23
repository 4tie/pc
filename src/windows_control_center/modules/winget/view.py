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
from windows_control_center.ui.design.tokens import FontSize, Spacing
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
        self._build_ui()
        self._refresh()

    def _build_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(Spacing.XXL, Spacing.XL, Spacing.XXL, Spacing.XL)
        layout.setSpacing(Spacing.MD)

        self._header = PageHeader(
            title="Winget Package Manager",
            subtitle="Install, uninstall, and upgrade packages",
            show_refresh=True,
        )
        self._header.refresh_requested.connect(self._refresh)
        layout.addWidget(self._header)

        filter_row = QHBoxLayout()
        filter_row.setSpacing(Spacing.SM)
        self._search = SearchField(placeholder="Filter packages...")
        self._search.text_changed.connect(self._on_filter)
        filter_row.addWidget(self._search, stretch=1)
        layout.addLayout(filter_row)

        self._table = SortableTable(columns=_COLUMNS)
        self._table.setAccessibleName("Winget packages list")
        layout.addWidget(self._table, stretch=1)

        btn_row = QHBoxLayout()
        btn_row.setSpacing(Spacing.SM)

        self._install_btn = QPushButton("Install")
        self._install_btn.setAccessibleName("Install selected package")
        self._install_btn.setEnabled(False)
        self._install_btn.clicked.connect(self._on_install)
        btn_row.addWidget(self._install_btn)

        self._uninstall_btn = QPushButton("Uninstall")
        self._uninstall_btn.setAccessibleName("Uninstall selected package")
        self._uninstall_btn.setEnabled(False)
        self._uninstall_btn.clicked.connect(self._on_uninstall)
        btn_row.addWidget(self._uninstall_btn)

        self._upgrade_btn = QPushButton("Upgrade")
        self._upgrade_btn.setAccessibleName("Upgrade selected package")
        self._upgrade_btn.setEnabled(False)
        self._upgrade_btn.clicked.connect(self._on_upgrade)
        btn_row.addWidget(self._upgrade_btn)

        btn_row.addStretch()
        layout.addLayout(btn_row)

        self._status_label = QLabel()
        self._status_label.setAccessibleName("Winget status")
        sf = self._status_label.font()
        sf.setPointSize(FontSize.CAPTION)
        self._status_label.setFont(sf)
        layout.addWidget(self._status_label)

        self._table.row_selected.connect(self._on_selection_changed)

    def _refresh(self) -> None:
        try:
            packages = self._vm.load_installed()
            self._populate_table(packages)
        except Exception as exc:
            _log.error("winget_load_failed", error=str(exc))
            self._status_label.setText(f"Error loading packages: {exc}")

    def _populate_table(self, packages: Any) -> None:
        rows = [
            [p.id, p.name, p.version, p.available_version, p.source]
            for p in packages
        ]
        self._table.set_data(rows)
        self._status_label.setText(f"{len(packages)} packages loaded")

    def _on_filter(self, text: str) -> None:
        filtered = self._vm.set_filter(text)
        self._populate_table(filtered)

    def _on_selection_changed(self, row: int) -> None:
        self._install_btn.setEnabled(True)
        self._uninstall_btn.setEnabled(True)
        self._upgrade_btn.setEnabled(True)

    def _on_install(self) -> None:
        row = self._table.get_selected_row()
        if row is None:
            return
        data = self._table.get_row(row)
        if not data:
            return
        package_id = data[0]
        confirmed = ConfirmationDialog.confirm(
            self,
            title="Install Package",
            message=f"Install package '{package_id}' via Winget?",
            risk_level=RiskLevel.MODERATE.value,
            confirm_text="Install",
        )
        if confirmed:
            result = self._vm.install(package_id)
            self._status_label.setText(result.message)
            self._refresh()

    def _on_uninstall(self) -> None:
        row = self._table.get_selected_row()
        if row is None:
            return
        data = self._table.get_row(row)
        if not data:
            return
        package_id = data[0]
        confirmed = ConfirmationDialog.confirm(
            self,
            title="Uninstall Package",
            message=f"Uninstall package '{package_id}' via Winget?\n\nThis may cause data loss.",
            risk_level=RiskLevel.MODERATE.value,
            confirm_text="Uninstall",
        )
        if confirmed:
            result = self._vm.uninstall(package_id)
            self._status_label.setText(result.message)
            self._refresh()

    def _on_upgrade(self) -> None:
        row = self._table.get_selected_row()
        if row is None:
            return
        data = self._table.get_row(row)
        if not data:
            return
        package_id = data[0]
        confirmed = ConfirmationDialog.confirm(
            self,
            title="Upgrade Package",
            message=f"Upgrade package '{package_id}' via Winget?",
            risk_level=RiskLevel.LOW.value,
            confirm_text="Upgrade",
        )
        if confirmed:
            result = self._vm.upgrade(package_id)
            self._status_label.setText(result.message)
            self._refresh()
