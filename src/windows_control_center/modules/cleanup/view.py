"""Cleanup module — View for disk cleanup and system maintenance."""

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
from windows_control_center.modules.cleanup.viewmodel import CleanupViewModel
from windows_control_center.ui.design.tokens import FontSize, Spacing
from windows_control_center.ui.tables.sortable_table import SortableTable
from windows_control_center.ui.widgets.confirmation_dialog import ConfirmationDialog
from windows_control_center.ui.widgets.page_header import PageHeader

_log: Any = structlog.get_logger(__name__)

_COLUMNS = ["Target", "Category", "Size", "Selected"]


class CleanupView(QWidget):
    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setAccessibleName("Cleanup")
        self._vm = CleanupViewModel()
        self._build_ui()
        self._refresh()

    def _build_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(Spacing.XXL, Spacing.XL, Spacing.XXL, Spacing.XL)
        layout.setSpacing(Spacing.MD)

        self._header = PageHeader(
            title="Disk Cleanup",
            subtitle="Remove temporary files and free disk space",
            show_refresh=True,
        )
        self._header.refresh_requested.connect(self._refresh)
        layout.addWidget(self._header)

        self._table = SortableTable(columns=_COLUMNS)
        self._table.setAccessibleName("Cleanup targets list")
        layout.addWidget(self._table, stretch=1)

        btn_row = QHBoxLayout()
        btn_row.setSpacing(Spacing.SM)

        self._clean_btn = QPushButton("Clean Selected")
        self._clean_btn.setAccessibleName("Clean selected targets")
        self._clean_btn.clicked.connect(self._on_clean)
        btn_row.addWidget(self._clean_btn)

        btn_row.addStretch()
        layout.addLayout(btn_row)

        self._status_label = QLabel()
        self._status_label.setAccessibleName("Cleanup status")
        sf = self._status_label.font()
        sf.setPointSize(FontSize.CAPTION)
        self._status_label.setFont(sf)
        layout.addWidget(self._status_label)

    def _refresh(self) -> None:
        try:
            targets = self._vm.scan_targets()
            self._populate_table(targets)
        except Exception as exc:
            _log.error("cleanup_scan_failed", error=str(exc))
            self._status_label.setText(f"Error scanning: {exc}")

    def _populate_table(self, targets: Any) -> None:
        rows = [
            [t.name, t.category, self._format_size(t.size_bytes), "Yes" if t.selected else "No"]
            for t in targets
        ]
        self._table.set_data(rows)
        total = sum(t.size_bytes for t in targets)
        self._status_label.setText(f"{len(targets)} targets found ({self._format_size(total)})")

    def _on_clean(self) -> None:
        targets = self._vm._targets
        selected = [t for t in targets if t.selected]
        if not selected:
            self._status_label.setText("No targets selected")
            return
        confirmed = ConfirmationDialog.confirm(
            self,
            title="Clean Disk",
            message=f"Clean {len(selected)} selected targets?\n\n"
                    "This will permanently delete files.",
            risk_level=RiskLevel.MODERATE.value,
            confirm_text="Clean",
        )
        if confirmed:
            result = self._vm.clean_selected()
            self._status_label.setText(result.message)
            self._refresh()

    @staticmethod
    def _format_size(size: int) -> str:
        if size < 1024:
            return f"{size} B"
        if size < 1024 * 1024:
            return f"{size / 1024:.1f} KB"
        if size < 1024 * 1024 * 1024:
            return f"{size / (1024 * 1024):.1f} MB"
        return f"{size / (1024 * 1024 * 1024):.2f} GB"
