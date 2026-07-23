from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QLabel, QVBoxLayout, QWidget

from windows_control_center.ui.design.tokens import FontSize, Spacing


class LoadingState(QWidget):
    def __init__(
        self, message: str = "Loading\u2026", parent: QWidget | None = None
    ) -> None:
        super().__init__(parent)
        self.setAccessibleName("Loading state")
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.setSpacing(Spacing.SM)

        self._label = QLabel(message)
        self._label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._label.setAccessibleName("Loading message")
        lf = self._label.font()
        lf.setPointSize(FontSize.BODY)
        self._label.setFont(lf)
        layout.addWidget(self._label)

    def set_message(self, msg: str) -> None:
        self._label.setText(msg)
