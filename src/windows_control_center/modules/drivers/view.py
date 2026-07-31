"""Drivers module — View for querying and exporting device drivers."""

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

from windows_control_center.core.errors.base import ElevationRequiredError
from windows_control_center.core.operations.model import RiskLevel
from windows_control_center.modules.drivers.viewmodel import DriverViewModel
from windows_control_center.ui.design.tokens import FontSize, Spacing
from windows_control_center.ui.tables.sortable_table import SortableTable
from windows_control_center.ui.widgets.confirmation_dialog import ConfirmationDialog
from windows_control_center.ui.widgets.error_state import ErrorState
from windows_control_center.ui.widgets.filter_bar import SearchField
from windows_control_center.ui.widgets.page_header import PageHeader
from PySide6.QtWidgets import QVBoxLayout

_log: Any = structlog.get_logger(__name__)

_COLUMNS = ["Provider", "Date", "Version", "Device Class", "INF Name"]


class DriversView(QWidget):
    def __init__(
        self,
        operation_manager: Any | None = None,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self.setAccessibleName("Drivers")
        self._vm = DriverViewModel()
        self._error_state: ErrorState | None = None
        self._build_ui()
        self._refresh()

    def _build_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(Spacing.XXL, Spacing.XL, Spacing.XXL, Spacing.XL)
        layout.setSpacing(Spacing.MD)

        self._header = PageHeader(
            title="Device Drivers",
            subtitle="View and export installed device drivers",
            show_refresh=True,
        )
        self._header.refresh_requested.connect(self._refresh)
        layout.addWidget(self._header)

        filter_row = QHBoxLayout()
        filter_row.setSpacing(Spacing.SM)
        self._search = SearchField(placeholder="Filter drivers...")
        self._search.text_changed.connect(self._on_filter)
        filter_row.addWidget(self._search, stretch=1)
        layout.addLayout(filter_row)

        self._table = SortableTable(columns=_COLUMNS)
        self._table.setAccessibleName("Drivers list")
        layout.addWidget(self._table, stretch=1)

        btn_row = QHBoxLayout()
        btn_row.setSpacing(Spacing.SM)

        self._export_btn = QPushButton("Export Drivers")
        self._export_btn.setAccessibleName("Export all drivers")
        self._export_btn.clicked.connect(self._on_export)
        btn_row.addWidget(self._export_btn)

        btn_row.addStretch()
        layout.addLayout(btn_row)

        self._status_label = QLabel()
        self._status_label.setAccessibleName("Drivers status")
        sf = self._status_label.font()
        sf.setPointSize(FontSize.CAPTION)
        self._status_label.setFont(sf)
        layout.addWidget(self._status_label)

    def _refresh(self) -> None:
        try:
            drivers = self._vm.load_drivers()
            self._show_table()
            self._populate_table(drivers)
        except ElevationRequiredError as exc:
            _log.warning("drivers_elevation_required", error=str(exc))
            self._show_error_state(exc.title, exc.explanation, exc.technical_details)
        except Exception as exc:
            _log.error("drivers_load_failed", error=str(exc))
            self._status_label.setText(f"Error loading drivers: {exc}")

    def _populate_table(self, drivers: Any) -> None:
        rows = [
            [d.provider, d.date, d.version, d.device_class, d.inf_name]
            for d in drivers
        ]
        self._table.set_data(rows)
        self._status_label.setText(f"{len(drivers)} drivers loaded")

    def _show_error_state(self, title: str, explanation: str, details: str) -> None:
        """Hide table and show error state widget."""
        if self._error_state is None:
            self._error_state = ErrorState(title=title, explanation=explanation, details=details)
            self._error_state.retry_requested.connect(self._refresh)
            layout = self.layout()
            assert layout is not None
            assert isinstance(layout, QVBoxLayout)
            layout.insertWidget(2, self._error_state)  # Insert after header
        else:
            self._error_state.set_error(title, explanation, details)
        self._table.hide()
        self._search.hide()
        self._export_btn.hide()
        self._status_label.hide()
        self._error_state.show()

    def _show_table(self) -> None:
        """Hide error state and show table."""
        if self._error_state is not None:
            self._error_state.hide()
        self._table.show()
        self._search.show()
        self._export_btn.show()
        self._status_label.show()

    def _on_filter(self, text: str) -> None:
        filtered = self._vm.set_filter(text)
        self._populate_table(filtered)

    def _on_export(self) -> None:
        import os
        default_dest = os.path.join(os.environ.get("USERPROFILE", ""), "Desktop", "ExportedDrivers")
        confirmed = ConfirmationDialog.confirm(
            self,
            title="Export Drivers",
            message=f"Export all drivers to:\n{default_dest}\n\nThis may take several minutes.",
            risk_level=RiskLevel.MODERATE.value,
            confirm_text="Export",
        )
        if confirmed:
            result = self._vm.export_drivers(default_dest)
            self._status_label.setText(result.message)
