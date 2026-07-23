"""UI tests for the sortable table system."""

from __future__ import annotations

import pytest

try:
    from PySide6.QtWidgets import QApplication

    _QT_AVAILABLE = True
except ImportError:
    _QT_AVAILABLE = False

pytestmark = pytest.mark.skipif(
    not _QT_AVAILABLE, reason="Qt not available"
)


@pytest.fixture(scope="session")
def qapp() -> QApplication:
    app = QApplication.instance()
    if app is None:
        app = QApplication([])
    return app  # type: ignore[return-value]


@pytest.mark.ui
class TestSortableTable:
    def test_creation(self, qapp: QApplication) -> None:
        from windows_control_center.ui.tables.sortable_table import SortableTable

        table = SortableTable(columns=["Name", "Status", "Risk"])
        assert table is not None

    def test_set_data(self, qapp: QApplication) -> None:
        from windows_control_center.ui.tables.sortable_table import SortableTable

        table = SortableTable(columns=["Name", "Status"])
        table.set_data([["Row1", "OK"], ["Row2", "Warning"]])
        assert table.set_row_count() == 2

    def test_append_row(self, qapp: QApplication) -> None:
        from windows_control_center.ui.tables.sortable_table import SortableTable

        table = SortableTable(columns=["Name"])
        table.set_data([["A"]])
        table.append_row(["B"])
        assert table.set_row_count() == 2

    def test_clear(self, qapp: QApplication) -> None:
        from windows_control_center.ui.tables.sortable_table import SortableTable

        table = SortableTable(columns=["Name"])
        table.set_data([["A"], ["B"]])
        table.clear()
        assert table.set_row_count() == 0

    def test_get_row(self, qapp: QApplication) -> None:
        from windows_control_center.ui.tables.sortable_table import SortableTable

        table = SortableTable(columns=["Name", "Value"])
        table.set_data([["A", "1"], ["B", "2"]])
        row = table.get_row(0)
        assert row == ["A", "1"]

    def test_get_row_out_of_bounds(self, qapp: QApplication) -> None:
        from windows_control_center.ui.tables.sortable_table import SortableTable

        table = SortableTable(columns=["Name"])
        assert table.get_row(99) is None

    def test_get_selected_row_none(self, qapp: QApplication) -> None:
        from windows_control_center.ui.tables.sortable_table import SortableTable

        table = SortableTable(columns=["Name"])
        assert table.get_selected_row() is None

    def test_set_column_width(self, qapp: QApplication) -> None:
        from windows_control_center.ui.tables.sortable_table import SortableTable

        table = SortableTable(columns=["Name"])
        table.set_column_width(0, 200)
        assert table is not None

    def test_model_data(self, qapp: QApplication) -> None:
        from windows_control_center.ui.tables.sortable_table import SortableTable

        table = SortableTable(columns=["Name", "Status"])
        table.set_data([["Test", "OK"]])
        model = table._model
        from PySide6.QtCore import QModelIndex

        idx = model.index(0, 0)
        assert model.data(idx) == "Test"

    def test_model_headers(self, qapp: QApplication) -> None:
        from PySide6.QtCore import Qt
        from windows_control_center.ui.tables.sortable_table import SortableTable

        table = SortableTable(columns=["Name", "Status"])
        model = table._model
        assert model.headerData(0, Qt.Orientation.Horizontal) == "Name"
        assert model.headerData(1, Qt.Orientation.Horizontal) == "Status"

    def test_model_row_column_count(self, qapp: QApplication) -> None:
        from windows_control_center.ui.tables.sortable_table import SortableTable

        table = SortableTable(columns=["A", "B", "C"])
        table.set_data([["1", "2", "3"], ["4", "5", "6"]])
        model = table._model
        assert model.rowCount() == 2
        assert model.columnCount() == 3

    def test_empty_data(self, qapp: QApplication) -> None:
        from windows_control_center.ui.tables.sortable_table import SortableTable

        table = SortableTable(columns=["Name"])
        assert table.set_row_count() == 0
