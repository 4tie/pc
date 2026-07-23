from __future__ import annotations

from PySide6.QtCore import Signal
from PySide6.QtWidgets import QHBoxLayout, QLabel, QLineEdit, QWidget

from windows_control_center.ui.design.tokens import ControlHeight, FontSize, Spacing


class SearchField(QWidget):
    text_changed = Signal(str)

    def __init__(
        self, placeholder: str = "Search\u2026", parent: QWidget | None = None
    ) -> None:
        super().__init__(parent)
        self.setAccessibleName("Search field")
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(Spacing.SM)

        self._icon = QLabel("\U0001F50D")
        self._icon.setAccessibleName("Search icon")
        self._icon.setFixedWidth(16)
        layout.addWidget(self._icon)

        self._input = QLineEdit()
        self._input.setPlaceholderText(placeholder)
        self._input.setAccessibleName("Search input")
        self._input.setFixedHeight(ControlHeight.MD)
        lf = self._input.font()
        lf.setPointSize(FontSize.BODY)
        self._input.setFont(lf)
        self._input.textChanged.connect(self.text_changed.emit)
        layout.addWidget(self._input, stretch=1)

    def text(self) -> str:
        return self._input.text()

    def set_text(self, text: str) -> None:
        self._input.setText(text)

    def clear(self) -> None:
        self._input.clear()

    def set_placeholder(self, text: str) -> None:
        self._input.setPlaceholderText(text)
