from __future__ import annotations

from PySide6.QtWidgets import QFrame, QGridLayout, QLabel, QWidget

from windows_control_center.ui.design.tokens import FontSize, Spacing


class KeyValuePanel(QWidget):
    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setAccessibleName("Key-value panel")
        self.setStyleSheet(
            "KeyValuePanel { background-color: palette(base); border: 1px solid palette(midlight); border-radius: 8px; padding: 8px; }"
        )
        self._grid = QGridLayout(self)
        self._grid.setContentsMargins(0, 0, 0, 0)
        self._grid.setSpacing(Spacing.SM)
        self._row = 0
        self._items: dict[str, tuple[QLabel, QLabel]] = {}

    def add_row(self, key: str, value: str = "", key_bold: bool = True) -> QLabel:
        key_lbl = QLabel(key)
        key_lbl.setAccessibleName(f"Key: {key}")
        kf = key_lbl.font()
        kf.setPointSize(FontSize.BODY)
        if key_bold:
            kf.setBold(True)
        key_lbl.setFont(kf)

        val_lbl = QLabel(value)
        val_lbl.setAccessibleName(f"Value: {key}")
        vf = val_lbl.font()
        vf.setPointSize(FontSize.BODY)
        val_lbl.setFont(vf)
        val_lbl.setWordWrap(True)

        self._grid.addWidget(key_lbl, self._row, 0)
        self._grid.addWidget(val_lbl, self._row, 1)
        self._items[key] = (key_lbl, val_lbl)
        self._row += 1
        return val_lbl

    def add_separator(self) -> None:
        line = QFrame()
        line.setFrameShape(QFrame.Shape.HLine)
        line.setFrameShadow(QFrame.Shadow.Sunken)
        self._grid.addWidget(line, self._row, 0, 1, 2)
        self._row += 1

    def set_value(self, key: str, value: str) -> None:
        if key in self._items:
            self._items[key][1].setText(value)

    def get_value(self, key: str) -> str:
        if key in self._items:
            return self._items[key][1].text()
        return ""
