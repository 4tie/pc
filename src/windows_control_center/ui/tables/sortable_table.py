from __future__ import annotations

from typing import Any

from PySide6.QtCore import (
    QAbstractTableModel,
    QItemSelection,
    QModelIndex,
    QPersistentModelIndex,
    Qt,
    Signal,
)
from PySide6.QtGui import QColor
from PySide6.QtWidgets import (
    QHeaderView,
    QTableView,
    QVBoxLayout,
    QWidget,
)

from windows_control_center.ui.design.tokens import (
    BorderRadius,
    FontSize,
)


class SortableTable(QWidget):
    row_selected = Signal(int)
    row_double_clicked = Signal(int)

    def __init__(
        self,
        columns: list[str],
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self.setAccessibleName("Data table")
        self._columns = columns
        self._data: list[list[Any]] = []
        self._sort_column = -1
        self._sort_order = Qt.SortOrder.AscendingOrder

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        self._model = _TableModel(columns, self)
        self._view = QTableView()
        self._view.setModel(self._model)
        self._view.setAlternatingRowColors(True)
        self._view.setSelectionBehavior(QTableView.SelectionBehavior.SelectRows)
        self._view.setSelectionMode(QTableView.SelectionMode.SingleSelection)
        self._view.setSortingEnabled(True)
        self._view.setShowGrid(False)
        self._view.verticalHeader().setVisible(False)
        self._view.horizontalHeader().setStretchLastSection(True)
        self._view.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.ResizeToContents
        )
        self._view.setAccessibleName("Table view")

        self._view.setStyleSheet(
            f"QTableView {{ background-color: palette(base); "
            f"alternate-background-color: palette(alternateBase); "
            f"border: 1px solid palette(mid); "
            f"border-radius: {BorderRadius.MD}px; "
            f"font-size: {FontSize.BODY}pt; }}"
            "QTableView::item { padding: 6px 8px; }"
            "QTableView::item:selected { background-color: palette(highlight); }"
            "QTableView::item:hover { background-color: palette(alternateBase); }"
        )

        self._view.clicked.connect(self._on_click)
        self._view.doubleClicked.connect(self._on_double_click)
        self._view.selectionModel().selectionChanged.connect(
            self._on_selection_changed
        )

        layout.addWidget(self._view)

    def set_data(self, rows: list[list[Any]]) -> None:
        self._data = [list(row) for row in rows]
        self._model.set_data(self._data)

    def append_row(self, row: list[Any]) -> None:
        self._data.append(list(row))
        self._model.set_data(self._data)

    def clear(self) -> None:
        self._data.clear()
        self._model.set_data([])

    def get_row(self, index: int) -> list[Any] | None:
        if 0 <= index < len(self._data):
            return list(self._data[index])
        return None

    def get_selected_row(self) -> int | None:
        indexes = self._view.selectionModel().selectedRows()
        if indexes:
            return indexes[0].row()
        return None

    def index_at(self, pos: Any) -> Any:
        """Return the QModelIndex at the given widget-relative position."""
        return self._view.indexAt(pos)

    def select_row(self, row: int) -> None:
        """Select the given row index."""
        self._view.selectRow(row)

    def set_column_width(self, column: int, width: int) -> None:
        self._view.horizontalHeader().resizeSection(column, width)

    def set_row_count(self) -> int:
        return len(self._data)

    def _on_click(self, index: QModelIndex) -> None:
        self.row_selected.emit(index.row())

    def _on_double_click(self, index: QModelIndex) -> None:
        self.row_double_clicked.emit(index.row())

    def _on_selection_changed(
        self,
        selected: QItemSelection,
        deselected: QItemSelection,
    ) -> None:
        indexes = selected.indexes()
        if indexes:
            self.row_selected.emit(indexes[0].row())


class _TableModel(QAbstractTableModel):
    def __init__(self, headers: list[str], parent: Any = None) -> None:
        super().__init__(parent)
        self._headers = headers
        self._data: list[list[Any]] = []

    def set_data(self, data: list[list[Any]]) -> None:
        self.beginResetModel()
        self._data = [list(row) for row in data]
        self.endResetModel()

    def rowCount(self, parent: QModelIndex | QPersistentModelIndex | None = None) -> int:  # noqa: N802
        return len(self._data)

    def columnCount(self, parent: QModelIndex | QPersistentModelIndex | None = None) -> int:  # noqa: N802
        return len(self._headers)

    def data(  # noqa: N802
        self, index: QModelIndex | QPersistentModelIndex, role: int = Qt.ItemDataRole.DisplayRole
    ) -> Any:
        if not index.isValid():
            return None
        row = index.row()
        col = index.column()
        if row >= len(self._data) or col >= len(self._data[row]):
            return None

        value = self._data[row][col]

        if role == Qt.ItemDataRole.DisplayRole:
            return str(value) if value is not None else "\u2014"

        if role == Qt.ItemDataRole.AccessibleTextRole:
            header = self._headers[col] if col < len(self._headers) else ""
            return f"{header}: {value}"

        if role == Qt.ItemDataRole.TextAlignmentRole:
            return Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter

        if role == Qt.ItemDataRole.ForegroundRole:
            if isinstance(value, str):
                lower = value.lower()
                if lower in ("error", "failed", "critical", "blocked"):
                    return QColor(220, 38, 38)
                if lower in ("warning", "degraded", "moderate"):
                    return QColor(202, 135, 0)
                if lower in ("ok", "healthy", "running", "passed", "success"):
                    return QColor(16, 124, 16)
            if isinstance(value, tuple) and len(value) == 3:
                return QColor(*value)

        return None

    def headerData(  # noqa: N802
        self,
        section: int,
        orientation: Qt.Orientation,
        role: int = Qt.ItemDataRole.DisplayRole,
    ) -> str | None:
        if (
            role == Qt.ItemDataRole.DisplayRole
            and orientation == Qt.Orientation.Horizontal
            and section < len(self._headers)
        ):
            return self._headers[section]
        return None

    def sort(  # noqa: E501
        self, column: int, order: Qt.SortOrder = Qt.SortOrder.AscendingOrder
    ) -> None:
        self.layoutAboutToBeChanged.emit()
        if column < len(self._headers):
            reverse = order == Qt.SortOrder.DescendingOrder
            try:
                key_fn = lambda row: row[column]  # noqa: E731
                self._data.sort(key=key_fn, reverse=reverse)
            except TypeError:
                key_fn = lambda row: str(row[column]) if column < len(row) else ""  # noqa: E731
                self._data.sort(key=key_fn, reverse=reverse)
        self.layoutChanged.emit()
