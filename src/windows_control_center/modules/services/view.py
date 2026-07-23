"""Services module — View for Windows service management."""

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
from windows_control_center.modules.services.viewmodel import ServicesViewModel
from windows_control_center.ui.design.tokens import FontSize, Spacing
from windows_control_center.ui.tables.sortable_table import SortableTable
from windows_control_center.ui.widgets.confirmation_dialog import ConfirmationDialog
from windows_control_center.ui.widgets.filter_bar import SearchField
from windows_control_center.ui.widgets.page_header import PageHeader

_log: Any = structlog.get_logger(__name__)

_COLUMNS = ["Name", "Display Name", "Status", "Start Type", "PID"]


class ServicesView(QWidget):
    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setAccessibleName("Services")
        self._vm = ServicesViewModel()
        self._build_ui()
        self._refresh()

    def _build_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(Spacing.XXL, Spacing.XL, Spacing.XXL, Spacing.XL)
        layout.setSpacing(Spacing.MD)

        self._header = PageHeader(
            title="Services",
            subtitle="Manage Windows services",
            show_refresh=True,
        )
        self._header.refresh_requested.connect(self._refresh)
        layout.addWidget(self._header)

        filter_row = QHBoxLayout()
        filter_row.setSpacing(Spacing.SM)
        self._search = SearchField(placeholder="Filter services...")
        self._search.text_changed.connect(self._on_filter)
        filter_row.addWidget(self._search, stretch=1)
        layout.addLayout(filter_row)

        self._table = SortableTable(columns=_COLUMNS)
        self._table.setAccessibleName("Services list")
        layout.addWidget(self._table, stretch=1)

        btn_row = QHBoxLayout()
        btn_row.setSpacing(Spacing.SM)

        self._start_btn = QPushButton("Start")
        self._start_btn.setAccessibleName("Start selected service")
        self._start_btn.setEnabled(False)
        self._start_btn.clicked.connect(self._on_start)
        btn_row.addWidget(self._start_btn)

        self._stop_btn = QPushButton("Stop")
        self._stop_btn.setAccessibleName("Stop selected service")
        self._stop_btn.setEnabled(False)
        self._stop_btn.clicked.connect(self._on_stop)
        btn_row.addWidget(self._stop_btn)

        btn_row.addStretch()
        layout.addLayout(btn_row)

        self._status_label = QLabel()
        self._status_label.setAccessibleName("Services status")
        sf = self._status_label.font()
        sf.setPointSize(FontSize.CAPTION)
        self._status_label.setFont(sf)
        layout.addWidget(self._status_label)

        self._table.row_selected.connect(self._on_selection_changed)

    def _refresh(self) -> None:
        try:
            services = self._vm.load_services()
            self._populate_table(services)
        except Exception as exc:
            _log.error("services_load_failed", error=str(exc))
            self._status_label.setText(f"Error loading services: {exc}")

    def _populate_table(self, services: Any) -> None:
        rows = [
            [s.name, s.display_name, s.status, s.start_type, str(s.pid or "")]
            for s in services
        ]
        self._table.set_data(rows)
        self._status_label.setText(f"{len(services)} services loaded")

    def _on_filter(self, text: str) -> None:
        filtered = self._vm.set_filter(text)
        self._populate_table(filtered)

    def _on_selection_changed(self, row: int) -> None:
        self._start_btn.setEnabled(True)
        self._stop_btn.setEnabled(True)

    def _on_start(self) -> None:
        row = self._table.get_selected_row()
        if row is None:
            return
        data = self._table.get_row(row)
        if not data:
            return
        name = data[0]
        confirmed = ConfirmationDialog.confirm(
            self,
            title="Start Service",
            message=f"Start Windows service '{name}'?",
            risk_level=RiskLevel.MODERATE.value,
            confirm_text="Start",
        )
        if confirmed:
            result = self._vm.start_service(name)
            self._status_label.setText(result.message)
            self._refresh()

    def _on_stop(self) -> None:
        row = self._table.get_selected_row()
        if row is None:
            return
        data = self._table.get_row(row)
        if not data:
            return
        name = data[0]
        confirmed = ConfirmationDialog.confirm(
            self,
            title="Stop Service",
            message=f"Stop Windows service '{name}'?",
            risk_level=RiskLevel.MODERATE.value,
            confirm_text="Stop",
        )
        if confirmed:
            result = self._vm.stop_service(name)
            self._status_label.setText(result.message)
            self._refresh()
