from __future__ import annotations

from PySide6.QtWidgets import QHBoxLayout, QLabel, QProgressBar, QVBoxLayout, QWidget

from windows_control_center.ui.design.tokens import FontSize, Spacing


class ProgressDisplay(QWidget):
    def __init__(
        self, label: str = "", parent: QWidget | None = None
    ) -> None:
        super().__init__(parent)
        self.setAccessibleName("Progress display")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(Spacing.XS)

        self._label = QLabel(label)
        self._label.setAccessibleName("Progress label")
        lf = self._label.font()
        lf.setPointSize(FontSize.CAPTION)
        self._label.setFont(lf)
        self._label.setVisible(bool(label))
        layout.addWidget(self._label)

        row = QHBoxLayout()
        row.setSpacing(Spacing.SM)

        self._bar = QProgressBar()
        self._bar.setRange(0, 100)
        self._bar.setValue(0)
        self._bar.setFixedHeight(16)
        self._bar.setAccessibleName("Progress bar")
        row.addWidget(self._bar, stretch=1)

        self._pct = QLabel("0%")
        self._pct.setAccessibleName("Progress percentage")
        pf = self._pct.font()
        pf.setPointSize(FontSize.CAPTION)
        self._pct.setFont(pf)
        row.addWidget(self._pct)

        layout.addLayout(row)

    def set_progress(self, value: int) -> None:
        clamped = max(0, min(100, value))
        self._bar.setValue(clamped)
        self._pct.setText(f"{clamped}%")

    def set_label(self, text: str) -> None:
        self._label.setText(text)
        self._label.setVisible(bool(text))
