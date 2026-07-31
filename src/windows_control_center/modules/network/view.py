"""Network module — View for network diagnostics and management."""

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
from windows_control_center.modules.network.viewmodel import NetworkViewModel
from windows_control_center.ui.design.tokens import FontSize, Spacing
from windows_control_center.ui.tables.sortable_table import SortableTable
from windows_control_center.ui.widgets.confirmation_dialog import ConfirmationDialog
from windows_control_center.ui.widgets.filter_bar import SearchField
from windows_control_center.ui.widgets.page_header import PageHeader

_log: Any = structlog.get_logger(__name__)

_COLUMNS = ["Name", "Status", "IP Address", "MAC Address", "DNS", "Speed"]


class NetworkView(QWidget):
    def __init__(
        self,
        operation_manager: Any | None = None,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self.setAccessibleName("Network")
        self._vm = NetworkViewModel()
        self._build_ui()
        self._refresh()

    def _build_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(Spacing.XXL, Spacing.XL, Spacing.XXL, Spacing.XL)
        layout.setSpacing(Spacing.MD)

        self._header = PageHeader(
            title="Network",
            subtitle="View adapters and manage network settings",
            show_refresh=True,
        )
        self._header.refresh_requested.connect(self._refresh)
        layout.addWidget(self._header)

        filter_row = QHBoxLayout()
        filter_row.setSpacing(Spacing.SM)
        self._search = SearchField(placeholder="Filter adapters...")
        self._search.text_changed.connect(self._on_filter)
        filter_row.addWidget(self._search, stretch=1)
        layout.addLayout(filter_row)

        self._table = SortableTable(columns=_COLUMNS)
        self._table.setAccessibleName("Network adapters list")
        layout.addWidget(self._table, stretch=1)

        btn_row = QHBoxLayout()
        btn_row.setSpacing(Spacing.SM)

        self._flush_btn = QPushButton("Flush DNS")
        self._flush_btn.setAccessibleName("Flush DNS cache")
        self._flush_btn.clicked.connect(self._on_flush_dns)
        btn_row.addWidget(self._flush_btn)

        self._reset_btn = QPushButton("Reset TCP/IP")
        self._reset_btn.setAccessibleName("Reset TCP/IP stack")
        self._reset_btn.clicked.connect(self._on_reset_tcp)
        btn_row.addWidget(self._reset_btn)

        btn_row.addStretch()
        layout.addLayout(btn_row)

        self._status_label = QLabel()
        self._status_label.setAccessibleName("Network status")
        sf = self._status_label.font()
        sf.setPointSize(FontSize.CAPTION)
        self._status_label.setFont(sf)
        layout.addWidget(self._status_label)

    def _refresh(self) -> None:
        try:
            adapters = self._vm.load_adapters()
            self._populate_table(adapters)
        except Exception as exc:
            _log.error("network_load_failed", error=str(exc))
            self._status_label.setText(f"Error loading adapters: {exc}")

    def _populate_table(self, adapters: Any) -> None:
        rows = [
            [a.name, a.status, a.ip_address, a.mac_address, a.dns_servers, a.speed]
            for a in adapters
        ]
        self._table.set_data(rows)
        self._status_label.setText(f"{len(adapters)} adapters loaded")

    def _on_filter(self, text: str) -> None:
        filtered = self._vm.set_filter(text)
        self._populate_table(filtered)

    def _on_flush_dns(self) -> None:
        confirmed = ConfirmationDialog.confirm(
            self,
            title="Flush DNS Cache",
            message="Flush the DNS resolver cache?",
            risk_level=RiskLevel.LOW.value,
            confirm_text="Flush",
        )
        if confirmed:
            result = self._vm.flush_dns()
            self._status_label.setText(result.message)

    def _on_reset_tcp(self) -> None:
        confirmed = ConfirmationDialog.confirm(
            self,
            title="Reset TCP/IP Stack",
            message="Reset the TCP/IP stack?\n\nA restart may be required.",
            risk_level=RiskLevel.HIGH.value,
            confirm_text="Reset",
        )
        if confirmed:
            result = self._vm.reset_tcp_ip()
            self._status_label.setText(result.message)
