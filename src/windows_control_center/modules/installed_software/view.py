"""Installed Software module — View for querying installed programs."""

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
from windows_control_center.modules.installed_software.viewmodel import InstalledSoftwareViewModel
from windows_control_center.ui.design.tokens import ControlHeight, FontSize, Spacing
from windows_control_center.ui.tables.sortable_table import SortableTable
from windows_control_center.ui.widgets.confirmation_dialog import ConfirmationDialog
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
            subtitle="View, upgrade, and uninstall programs installed on this system",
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
        self._table.row_selected.connect(self._on_selection_changed)
        layout.addWidget(self._table, stretch=1)

        btn_row = QHBoxLayout()
        btn_row.setSpacing(Spacing.SM)

        self._uninstall_btn = QPushButton("Uninstall")
        self._uninstall_btn.setAccessibleName("Uninstall selected software")
        self._uninstall_btn.setEnabled(False)
        self._uninstall_btn.setFixedHeight(ControlHeight.LG)
        self._uninstall_btn.clicked.connect(self._on_uninstall)
        btn_row.addWidget(self._uninstall_btn)

        self._upgrade_btn = QPushButton("Upgrade")
        self._upgrade_btn.setAccessibleName("Upgrade selected software via Winget")
        self._upgrade_btn.setEnabled(False)
        self._upgrade_btn.setFixedHeight(ControlHeight.LG)
        self._upgrade_btn.clicked.connect(self._on_upgrade)
        btn_row.addWidget(self._upgrade_btn)

        self._upgrade_all_btn = QPushButton("Upgrade All")
        self._upgrade_all_btn.setAccessibleName("Upgrade all software via Winget")
        self._upgrade_all_btn.setFixedHeight(ControlHeight.LG)
        self._upgrade_all_btn.clicked.connect(self._on_upgrade_all)
        btn_row.addWidget(self._upgrade_all_btn)

        btn_row.addStretch()
        layout.addLayout(btn_row)

        self._status_label = QLabel()
        self._status_label.setAccessibleName("Installed software status")
        sf = self._status_label.font()
        sf.setPointSize(FontSize.CAPTION)
        self._status_label.setFont(sf)
        layout.addWidget(self._status_label)

    def _refresh(self) -> None:
        self._set_action_buttons_enabled(False)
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
        self._set_action_buttons_enabled(False)

    def _on_selection_changed(self, row: int) -> None:
        self._set_action_buttons_enabled(True)

    def _set_action_buttons_enabled(self, enabled: bool) -> None:
        self._uninstall_btn.setEnabled(enabled)
        self._upgrade_btn.setEnabled(enabled)

    def _on_uninstall(self) -> None:
        row = self._table.get_selected_row()
        if row is None:
            return
        data = self._table.get_row(row)
        if not data:
            return
        name = data[0]
        confirmed = ConfirmationDialog.confirm(
            self,
            title="Uninstall Application",
            message=(
                f"Uninstall '{name}' from this machine?\n\n"
                "This action may remove application data."
            ),
            risk_level=RiskLevel.MODERATE.value,
            confirm_text="Uninstall",
        )
        if confirmed:
            result = self._vm.uninstall(name)
            self._status_label.setText(result.message)
            if result.failed:
                _log.error("installed_software_uninstall_failed", error=result.technical_details)
            self._refresh()

    def _on_upgrade(self) -> None:
        """Upgrade selected software via Winget."""
        row = self._table.get_selected_row()
        if row is None:
            return
        data = self._table.get_row(row)
        if not data:
            return
        name = data[0]
        confirmed = ConfirmationDialog.confirm(
            self,
            title="Upgrade Application",
            message=(
                f"Upgrade '{name}' to the latest version via Winget?\n\n"
                "This may require an internet connection and could take several minutes."
            ),
            risk_level=RiskLevel.LOW.value,
            confirm_text="Upgrade",
        )
        if confirmed:
            # Use the name as the package ID for Winget
            result = self._vm.upgrade_winget(name)
            self._status_label.setText(result.message)
            if result.failed:
                _log.error("installed_software_upgrade_failed", error=result.technical_details)
            self._refresh()

    def _on_upgrade_all(self) -> None:
        """Upgrade all software via Winget."""
        confirmed = ConfirmationDialog.confirm(
            self,
            title="Upgrade All Applications",
            message=(
                "Upgrade all installed applications to their latest versions via Winget?\n\n"
                "This may take several minutes and require restarts for some applications."
            ),
            risk_level=RiskLevel.MODERATE.value,
            confirm_text="Upgrade All",
        )
        if confirmed:
            result = self._vm.upgrade_all_winget()
            self._status_label.setText(result.message)
            if result.failed:
                _log.error("installed_software_upgrade_all_failed", error=result.technical_details)
            self._refresh()
