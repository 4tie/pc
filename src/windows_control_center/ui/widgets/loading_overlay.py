"""Loading overlay widget — displays a translucent overlay with a message."""

from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QLabel, QWidget


class LoadingOverlay(QWidget):
    def __init__(self, message: str = "Loading...", parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setAccessibleName("Loading overlay")
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents, False)
        self.setAutoFillBackground(True)
        palette = self.palette()
        palette.setColor(self.backgroundRole(), Qt.GlobalColor.black)
        self.setPalette(palette)
        self.setStyleSheet("background-color: rgba(0, 0, 0, 128);")

        layout = self.layout()
        if layout is None:
            from PySide6.QtWidgets import QVBoxLayout
            layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        label = QLabel(message)
        label.setStyleSheet("color: palette(text); font-size: 14pt; background: transparent;")
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(label)

    def show_overlay(self) -> None:
        if self.parent():
            self.setGeometry(self.parent().rect())
        self.show()
        self.raise_()

    def hide_overlay(self) -> None:
        self.hide()
