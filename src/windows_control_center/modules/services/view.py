"""Services module — View for Windows service management."""

from __future__ import annotations

from typing import Any

import structlog
from PySide6.QtCore import QPoint, Qt, QTimer
from PySide6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QMenu,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from windows_control_center.core.operations.manager import OperationManager
from windows_control_center.core.operations.model import RiskLevel
from windows_control_center.modules.services.viewmodel import ServicesViewModel
from windows_control_center.ui.design.tokens import FontSize, Spacing
from windows_control_center.ui.tables.sortable_table import SortableTable
from windows_control_center.ui.widgets.confirmation_dialog import ConfirmationDialog
from windows_control_center.ui.widgets.filter_bar import SearchField
from windows_control_center.ui.widgets.loading_overlay import LoadingOverlay
from windows_control_center.ui.widgets.page_header import PageHeader

_log: Any = structlog.get_logger(__name__)

_COLUMNS = ["Name", "Display Name", "Status", "Start Type", "PID"]


class ServicesView(QWidget):
    def __init__(
        self,
        operation_manager: OperationManager | None = None,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self.setAccessibleName("Services")
        self._vm = ServicesViewModel(operation_manager=operation_manager, parent=self)
        self._loading_overlay: LoadingOverlay | None = None
        self._build_ui()
        self._connect_signals()
        self._refresh_async()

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
        self._table.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self._table.customContextMenuRequested.connect(self._show_context_menu)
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

    def _connect_signals(self) -> None:
        """Connect viewmodel signals to UI updates."""
        self._vm.services_loaded.connect(self._on_services_loaded)
        self._vm.loading_changed.connect(self._on_loading_changed)
        self._vm.operation_failed.connect(self._on_operation_failed)

    def _refresh_async(self) -> None:
        """Refresh services using async method."""
        self._vm.load_services_async()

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
            # Delay refresh to allow service state transition
            QTimer.singleShot(1500, self._refresh_async)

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
            # Delay refresh to allow service state transition
            QTimer.singleShot(1500, self._refresh_async)

    def _on_services_loaded(self, services: Any) -> None:
        """Handle async services loaded signal."""
        self._populate_table(services)

    def _on_loading_changed(self, loading: bool) -> None:
        """Handle loading state change."""
        if loading:
            if not self._loading_overlay:
                self._loading_overlay = LoadingOverlay("Loading services...", parent=self)
                self._loading_overlay.show_overlay()
        else:
            if self._loading_overlay:
                self._loading_overlay.hide_overlay()
                self._loading_overlay = None

    def _on_operation_failed(self, error: Exception) -> None:
        """Handle operation failure."""
        _log.error("services_operation_failed", error=str(error))
        self._status_label.setText(f"Error: {error}")

    def _show_context_menu(self, pos: QPoint) -> None:
        """Show context menu for service management."""
        # Get the index at the position using the internal view
        index = self._table._view.indexAt(pos)
        if not index.isValid():
            return

        row = index.row()
        self._table._view.selectRow(row)
        data = self._table.get_row(row)
        if not data:
            return

        status = data[2] if len(data) > 2 else ""

        menu = QMenu(self)

        # Start action
        start_action = menu.addAction("Start")
        start_action.setEnabled(status != "RUNNING")
        start_action.triggered.connect(lambda: self._on_start())

        # Stop action
        stop_action = menu.addAction("Stop")
        stop_action.setEnabled(status == "RUNNING")
        stop_action.triggered.connect(lambda: self._on_stop())

        menu.addSeparator()

        # Restart action
        restart_action = menu.addAction("Restart")
        restart_action.setEnabled(status == "RUNNING")
        restart_action.triggered.connect(lambda: self._on_restart())

        # Pause action
        pause_action = menu.addAction("Pause")
        pause_action.setEnabled(status == "RUNNING")
        pause_action.triggered.connect(lambda: self._on_pause())

        # Resume action
        resume_action = menu.addAction("Resume")
        resume_action.setEnabled(status == "PAUSED")
        resume_action.triggered.connect(lambda: self._on_resume())

        menu.exec_(self._table._view.mapToGlobal(pos))

    def _on_restart(self) -> None:
        row = self._table.get_selected_row()
        if row is None:
            return
        data = self._table.get_row(row)
        if not data:
            return
        name = data[0]
        confirmed = ConfirmationDialog.confirm(
            self,
            title="Restart Service",
            message=f"Restart Windows service '{name}'?",
            risk_level=RiskLevel.MODERATE.value,
            confirm_text="Restart",
        )
        if confirmed:
            result = self._vm.restart_service(name)
            self._status_label.setText(result.message)
            # Delay refresh to allow service state transition
            QTimer.singleShot(2000, self._refresh_async)

    def _on_pause(self) -> None:
        row = self._table.get_selected_row()
        if row is None:
            return
        data = self._table.get_row(row)
        if not data:
            return
        name = data[0]
        confirmed = ConfirmationDialog.confirm(
            self,
            title="Pause Service",
            message=f"Pause Windows service '{name}'?",
            risk_level=RiskLevel.MODERATE.value,
            confirm_text="Pause",
        )
        if confirmed:
            result = self._vm.pause_service(name)
            self._status_label.setText(result.message)
            # Delay refresh to allow service state transition
            QTimer.singleShot(1500, self._refresh_async)

    def _on_resume(self) -> None:
        row = self._table.get_selected_row()
        if row is None:
            return
        data = self._table.get_row(row)
        if not data:
            return
        name = data[0]
        confirmed = ConfirmationDialog.confirm(
            self,
            title="Resume Service",
            message=f"Resume Windows service '{name}'?",
            risk_level=RiskLevel.MODERATE.value,
            confirm_text="Resume",
        )
        if confirmed:
            result = self._vm.resume_service(name)
            self._status_label.setText(result.message)
            # Delay refresh to allow service state transition
            QTimer.singleShot(1500, self._refresh_async)
