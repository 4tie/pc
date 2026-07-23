"""Tweaks module — View for system tweaks and optimizations."""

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
from windows_control_center.modules.tweaks.viewmodel import TweakViewModel
from windows_control_center.ui.design.tokens import FontSize, Spacing
from windows_control_center.ui.tables.sortable_table import SortableTable
from windows_control_center.ui.widgets.confirmation_dialog import ConfirmationDialog
from windows_control_center.ui.widgets.filter_bar import SearchField
from windows_control_center.ui.widgets.page_header import PageHeader

_log: Any = structlog.get_logger(__name__)

_COLUMNS = ["Name", "Category", "Current", "Recommended", "Risk", "Description"]


class TweaksView(QWidget):
    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setAccessibleName("Tweaks")
        self._vm = TweakViewModel()
        self._build_ui()
        self._refresh()

    def _build_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(Spacing.XXL, Spacing.XL, Spacing.XXL, Spacing.XL)
        layout.setSpacing(Spacing.MD)

        self._header = PageHeader(
            title="System Tweaks",
            subtitle="Optimize power, visuals, and privacy settings",
            show_refresh=True,
        )
        self._header.refresh_requested.connect(self._refresh)
        layout.addWidget(self._header)

        filter_row = QHBoxLayout()
        filter_row.setSpacing(Spacing.SM)
        self._search = SearchField(placeholder="Filter tweaks...")
        self._search.text_changed.connect(self._on_filter)
        filter_row.addWidget(self._search, stretch=1)
        layout.addLayout(filter_row)

        self._table = SortableTable(columns=_COLUMNS)
        self._table.setAccessibleName("System tweaks list")
        layout.addWidget(self._table, stretch=1)

        btn_row = QHBoxLayout()
        btn_row.setSpacing(Spacing.SM)

        self._apply_btn = QPushButton("Apply")
        self._apply_btn.setAccessibleName("Apply selected tweak")
        self._apply_btn.setEnabled(False)
        self._apply_btn.clicked.connect(self._on_apply)
        btn_row.addWidget(self._apply_btn)

        btn_row.addStretch()
        layout.addLayout(btn_row)

        self._status_label = QLabel()
        self._status_label.setAccessibleName("Tweaks status")
        sf = self._status_label.font()
        sf.setPointSize(FontSize.CAPTION)
        self._status_label.setFont(sf)
        layout.addWidget(self._status_label)

        self._table.row_selected.connect(self._on_selection_changed)

    def _refresh(self) -> None:
        try:
            tweaks = self._vm.load_tweaks()
            self._populate_table(tweaks)
        except Exception as exc:
            _log.error("tweaks_load_failed", error=str(exc))
            self._status_label.setText(f"Error loading tweaks: {exc}")

    def _populate_table(self, tweaks: Any) -> None:
        rows = [
            [t.name, t.category, t.current_value, t.recommended_value, t.risk_level, t.description]
            for t in tweaks
        ]
        self._table.set_data(rows)
        self._status_label.setText(f"{len(tweaks)} tweaks available")

    def _on_filter(self, text: str) -> None:
        filtered = self._vm.set_filter(text)
        self._populate_table(filtered)

    def _on_selection_changed(self, row: int) -> None:
        self._apply_btn.setEnabled(True)

    def _on_apply(self) -> None:
        row = self._table.get_selected_row()
        if row is None:
            return
        data = self._table.get_row(row)
        if not data:
            return
        name = data[0]
        risk = data[4]
        tweaks = self._vm.get_filtered_tweaks()
        if row >= len(tweaks):
            return
        tweak = tweaks[row]
        risk_level = RiskLevel.MODERATE.value
        if risk == "high":
            risk_level = RiskLevel.HIGH.value
        elif risk == "low":
            risk_level = RiskLevel.LOW.value
        confirmed = ConfirmationDialog.confirm(
            self,
            title="Apply Tweak",
            message=f"Apply tweak '{name}'?\n\n{data[5]}",
            risk_level=risk_level,
            confirm_text="Apply",
        )
        if confirmed:
            result = self._vm.apply_tweak(tweak)
            self._status_label.setText(result.message)
            self._refresh()
