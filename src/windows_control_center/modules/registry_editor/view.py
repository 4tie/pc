"""Registry Editor module — View for browsing and editing registry."""

from __future__ import annotations

from typing import Any

import structlog
from PySide6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QSplitter,
    QVBoxLayout,
    QWidget,
)

from windows_control_center.core.operations.manager import OperationManager
from windows_control_center.modules.registry_editor.viewmodel import RegistryEditorViewModel
from windows_control_center.ui.design.tokens import FontSize, Spacing
from windows_control_center.ui.tables.sortable_table import SortableTable
from windows_control_center.ui.widgets.loading_overlay import LoadingOverlay
from windows_control_center.ui.widgets.page_header import PageHeader

_log: Any = structlog.get_logger(__name__)

_KEY_COLUMNS = ["Subkeys"]
_VALUE_COLUMNS = ["Name", "Type", "Data"]


class RegistryEditorView(QWidget):
    def __init__(
        self,
        operation_manager: OperationManager | None = None,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self.setAccessibleName("Registry Editor")
        self._vm = RegistryEditorViewModel(operation_manager=operation_manager, parent=self)
        self._loading_overlay: LoadingOverlay | None = None
        self._build_ui()
        self._connect_signals()
        self._navigate()

    def _build_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(Spacing.XXL, Spacing.XL, Spacing.XXL, Spacing.XL)
        layout.setSpacing(Spacing.MD)

        self._header = PageHeader(
            title="Registry Editor",
            subtitle="Browse and edit Windows registry keys and values",
            show_refresh=False,
        )
        layout.addWidget(self._header)

        path_row = QHBoxLayout()
        path_row.setSpacing(Spacing.SM)

        self._path_edit = QLineEdit()
        self._path_edit.setAccessibleName("Registry path")
        self._path_edit.setText(self._vm.current_path)
        self._path_edit.returnPressed.connect(self._on_navigate_path)
        path_row.addWidget(self._path_edit, stretch=1)

        self._go_btn = QPushButton("Go")
        self._go_btn.setAccessibleName("Navigate to path")
        self._go_btn.clicked.connect(self._on_navigate_path)
        path_row.addWidget(self._go_btn)

        self._up_btn = QPushButton("Up")
        self._up_btn.setAccessibleName("Navigate to parent key")
        self._up_btn.clicked.connect(self._on_navigate_up)
        path_row.addWidget(self._up_btn)

        layout.addLayout(path_row)

        splitter = QSplitter()
        self._keys_table = SortableTable(columns=_KEY_COLUMNS)
        self._keys_table.setAccessibleName("Registry subkeys")
        splitter.addWidget(self._keys_table)

        self._values_table = SortableTable(columns=_VALUE_COLUMNS)
        self._values_table.setAccessibleName("Registry values")
        splitter.addWidget(self._values_table)

        layout.addWidget(splitter, stretch=1)

        self._status_label = QLabel()
        self._status_label.setAccessibleName("Registry status")
        sf = self._status_label.font()
        sf.setPointSize(FontSize.CAPTION)
        self._status_label.setFont(sf)
        layout.addWidget(self._status_label)

        self._keys_table.row_selected.connect(self._on_key_selected)

    def _connect_signals(self) -> None:
        """Connect viewmodel signals to UI updates."""
        self._vm.loading_changed.connect(self._on_loading_changed)
        self._vm.operation_failed.connect(self._on_operation_failed)

    def _navigate(self) -> None:
        try:
            keys, values = self._vm.navigate_to(
                self._vm._current_hive, self._vm._current_path,
            )
            self._path_edit.setText(self._vm.current_path)
            self._keys_table.set_data([[k] for k in keys])
            self._values_table.set_data(
                [[v.name, v.type, str(v.data)] for v in values]
            )
            self._status_label.setText(
                f"{len(keys)} subkeys, {len(values)} values"
            )
        except Exception as exc:
            _log.error("registry_navigate_failed", error=str(exc))
            self._status_label.setText(f"Error: {exc}")

    def _on_navigate_path(self) -> None:
        path = self._path_edit.text().strip()
        if "\\" in path:
            parts = path.split("\\", 1)
            hive = parts[0]
            subpath = parts[1] if len(parts) > 1 else ""
        else:
            hive = path
            subpath = ""
        self._vm.navigate_to(hive, subpath)
        self._navigate()

    def _on_navigate_up(self) -> None:
        self._vm.navigate_up()
        self._navigate()

    def _on_key_selected(self, row: int) -> None:
        data = self._keys_table.get_row(row)
        if not data:
            return
        key_name = data[0]
        current = self._vm._current_path
        new_path = f"{current}\\{key_name}" if current else key_name
        self._vm.navigate_to(self._vm._current_hive, new_path)
        self._navigate()

    def _on_loading_changed(self, loading: bool) -> None:
        """Handle loading state change."""
        if loading:
            if not self._loading_overlay:
                self._loading_overlay = LoadingOverlay("Loading registry...", parent=self)
                self._loading_overlay.show_overlay()
        else:
            if self._loading_overlay:
                self._loading_overlay.hide_overlay()
                self._loading_overlay = None

    def _on_operation_failed(self, error: Exception) -> None:
        """Handle operation failure."""
        _log.error("registry_operation_failed", error=str(error))
        self._status_label.setText(f"Error: {error}")
