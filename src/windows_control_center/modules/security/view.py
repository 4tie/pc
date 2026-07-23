"""Security module — View for Windows Defender and firewall management."""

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
from windows_control_center.modules.security.viewmodel import SecurityViewModel
from windows_control_center.ui.design.tokens import FontSize, Spacing
from windows_control_center.ui.tables.sortable_table import SortableTable
from windows_control_center.ui.widgets.confirmation_dialog import ConfirmationDialog
from windows_control_center.ui.widgets.filter_bar import SearchField
from windows_control_center.ui.widgets.page_header import PageHeader

_log: Any = structlog.get_logger(__name__)

_COLUMNS = ["Name", "Direction", "Action", "Enabled", "Profile", "Program"]


class SecurityView(QWidget):
    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setAccessibleName("Security")
        self._vm = SecurityViewModel()
        self._build_ui()
        self._refresh()

    def _build_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(Spacing.XXL, Spacing.XL, Spacing.XXL, Spacing.XL)
        layout.setSpacing(Spacing.MD)

        self._header = PageHeader(
            title="Security",
            subtitle="Windows Defender status and firewall rules",
            show_refresh=True,
        )
        self._header.refresh_requested.connect(self._refresh)
        layout.addWidget(self._header)

        self._defender_label = QLabel()
        self._defender_label.setAccessibleName("Defender status")
        sf = self._defender_label.font()
        sf.setPointSize(FontSize.CAPTION)
        self._defender_label.setFont(sf)
        layout.addWidget(self._defender_label)

        btn_row_top = QHBoxLayout()
        btn_row_top.setSpacing(Spacing.SM)

        self._enable_btn = QPushButton("Enable Real-time")
        self._enable_btn.setAccessibleName("Enable Windows Defender real-time protection")
        self._enable_btn.clicked.connect(self._on_enable_realtime)
        btn_row_top.addWidget(self._enable_btn)

        self._disable_btn = QPushButton("Disable Real-time")
        self._disable_btn.setAccessibleName("Disable Windows Defender real-time protection")
        self._disable_btn.clicked.connect(self._on_disable_realtime)
        btn_row_top.addWidget(self._disable_btn)

        btn_row_top.addStretch()
        layout.addLayout(btn_row_top)

        filter_row = QHBoxLayout()
        filter_row.setSpacing(Spacing.SM)
        self._search = SearchField(placeholder="Filter firewall rules...")
        self._search.text_changed.connect(self._on_filter)
        filter_row.addWidget(self._search, stretch=1)
        layout.addLayout(filter_row)

        self._table = SortableTable(columns=_COLUMNS)
        self._table.setAccessibleName("Firewall rules list")
        layout.addWidget(self._table, stretch=1)

        self._status_label = QLabel()
        self._status_label.setAccessibleName("Security status")
        sf2 = self._status_label.font()
        sf2.setPointSize(FontSize.CAPTION)
        self._status_label.setFont(sf2)
        layout.addWidget(self._status_label)

    def _refresh(self) -> None:
        try:
            status = self._vm.load_defender_status()
            rtp = status.get("RealTimeProtectionEnabled", "Unknown")
            self._defender_label.setText(f"Real-time Protection: {rtp}")
            rules = self._vm.load_firewall_rules()
            self._populate_table(rules)
        except Exception as exc:
            _log.error("security_load_failed", error=str(exc))
            self._status_label.setText(f"Error loading security info: {exc}")

    def _populate_table(self, rules: Any) -> None:
        rows = [
            [r.name, r.direction, r.action, "Yes" if r.enabled else "No", r.profile, r.program]
            for r in rules
        ]
        self._table.set_data(rows)
        self._status_label.setText(f"{len(rules)} firewall rules loaded")

    def _on_filter(self, text: str) -> None:
        filtered = self._vm.set_filter(text)
        self._populate_table(filtered)

    def _on_enable_realtime(self) -> None:
        confirmed = ConfirmationDialog.confirm(
            self,
            title="Enable Real-time Protection",
            message="Enable Windows Defender real-time protection?",
            risk_level=RiskLevel.MODERATE.value,
            confirm_text="Enable",
        )
        if confirmed:
            result = self._vm.toggle_realtime(True)
            self._status_label.setText(result.message)
            self._refresh()

    def _on_disable_realtime(self) -> None:
        confirmed = ConfirmationDialog.confirm(
            self,
            title="Disable Real-time Protection",
            message="Disable Windows Defender real-time protection?\n\n"
                    "This reduces system security.",
            risk_level=RiskLevel.HIGH.value,
            confirm_text="Disable",
        )
        if confirmed:
            result = self._vm.toggle_realtime(False)
            self._status_label.setText(result.message)
            self._refresh()
