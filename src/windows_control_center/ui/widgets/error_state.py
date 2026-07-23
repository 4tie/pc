from __future__ import annotations

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QPushButton,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from windows_control_center.ui.design.tokens import FontSize, Spacing
from windows_control_center.ui.theme import color_for_status


class ErrorState(QWidget):
    retry_requested = Signal()

    def __init__(
        self,
        title: str = "Error",
        explanation: str = "",
        details: str = "",
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self.setAccessibleName("Error state")
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.setSpacing(Spacing.SM)
        layout.setContentsMargins(Spacing.XXL, Spacing.XXL, Spacing.XXL, Spacing.XXL)

        r, g, b = color_for_status("error")
        self._title = QLabel(title)
        self._title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._title.setAccessibleName("Error title")
        tf = self._title.font()
        tf.setPointSize(FontSize.SUBHEADING)
        tf.setBold(True)
        self._title.setFont(tf)
        self._title.setStyleSheet(f"color: rgb({r},{g},{b});")
        layout.addWidget(self._title)

        self._explanation = QLabel(explanation)
        self._explanation.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._explanation.setWordWrap(True)
        self._explanation.setAccessibleName("Error explanation")
        ef = self._explanation.font()
        ef.setPointSize(FontSize.BODY)
        self._explanation.setFont(ef)
        layout.addWidget(self._explanation)

        self._details = QTextEdit()
        self._details.setPlainText(details)
        self._details.setReadOnly(True)
        self._details.setVisible(bool(details))
        self._details.setAccessibleName("Error technical details")
        self._details.setMaximumHeight(120)
        layout.addWidget(self._details)

        btn_row = QHBoxLayout()
        btn_row.setSpacing(Spacing.SM)
        btn_row.addStretch()

        self._retry_btn = QPushButton("Retry")
        self._retry_btn.setAccessibleName("Retry operation")
        self._retry_btn.clicked.connect(self.retry_requested.emit)
        btn_row.addWidget(self._retry_btn)

        layout.addLayout(btn_row)

    def set_error(self, title: str, explanation: str, details: str = "") -> None:
        self._title.setText(title)
        self._explanation.setText(explanation)
        self._details.setPlainText(details)
        self._details.setVisible(bool(details))
