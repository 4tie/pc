from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QLabel, QVBoxLayout, QWidget

from windows_control_center.ui.design.tokens import FontSize, Spacing


class EmptyState(QWidget):
    def __init__(
        self,
        title: str = "No items",
        description: str = "",
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self.setAccessibleName("Empty state")
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.setSpacing(Spacing.SM)
        layout.setContentsMargins(Spacing.XXL, Spacing.XXL, Spacing.XXL, Spacing.XXL)

        self._title = QLabel(title)
        self._title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._title.setAccessibleName("Empty state title")
        tf = self._title.font()
        tf.setPointSize(FontSize.SUBHEADING)
        tf.setBold(True)
        self._title.setFont(tf)
        layout.addWidget(self._title)

        self._desc = QLabel(description)
        self._desc.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._desc.setWordWrap(True)
        self._desc.setAccessibleName("Empty state description")
        df = self._desc.font()
        df.setPointSize(FontSize.BODY)
        self._desc.setFont(df)
        layout.addWidget(self._desc)
