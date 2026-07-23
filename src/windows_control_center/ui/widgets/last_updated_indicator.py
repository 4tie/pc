from __future__ import annotations

from PySide6.QtWidgets import QHBoxLayout, QLabel, QWidget

from windows_control_center.ui.design.tokens import FontSize, Spacing


class LastUpdatedIndicator(QWidget):
    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setAccessibleName("Last updated indicator")
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(Spacing.XS)

        self._dot = QLabel()
        self._dot.setFixedSize(6, 6)
        self._dot.setStyleSheet(
            "background-color: palette(mid); border-radius: 3px;"
        )
        layout.addWidget(self._dot)

        self._label = QLabel("Last updated: \u2014")
        self._label.setAccessibleName("Last updated timestamp")
        lf = self._label.font()
        lf.setPointSize(FontSize.CAPTION)
        self._label.setFont(lf)
        layout.addWidget(self._label)

        layout.addStretch()

    def set_timestamp(self, text: str) -> None:
        self._label.setText(f"Last updated: {text}")

    def set_fresh(self, fresh: bool) -> None:
        if fresh:
            self._dot.setStyleSheet(
                "background-color: rgb(16,124,16); border-radius: 3px;"
            )
        else:
            self._dot.setStyleSheet(
                "background-color: palette(mid); border-radius: 3px;"
            )
