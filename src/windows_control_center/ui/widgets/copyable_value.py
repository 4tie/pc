from __future__ import annotations

from PySide6.QtWidgets import QApplication, QHBoxLayout, QLabel, QPushButton, QWidget

from windows_control_center.ui.design.tokens import FontSize, Spacing


class CopyableValue(QWidget):
    def __init__(
        self, label: str = "", value: str = "", parent: QWidget | None = None
    ) -> None:
        super().__init__(parent)
        self.setAccessibleName(f"Copyable value: {label}")
        self._value = value

        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(Spacing.SM)

        if label:
            lbl = QLabel(f"{label}:")
            lbl.setAccessibleName("Value label")
            lf = lbl.font()
            lf.setPointSize(FontSize.BODY)
            lf.setBold(True)
            lbl.setFont(lf)
            layout.addWidget(lbl)

        self._value_label = QLabel(value)
        self._value_label.setAccessibleName(f"Value: {label}" if label else "Value")
        vf = self._value_label.font()
        vf.setPointSize(FontSize.BODY)
        self._value_label.setFont(vf)
        layout.addWidget(self._value_label, stretch=1)

        self._copy_btn = QPushButton("Copy")
        self._copy_btn.setAccessibleName("Copy value to clipboard")
        self._copy_btn.setToolTip("Copy this value to the clipboard")
        self._copy_btn.setFixedWidth(48)
        self._copy_btn.setFixedHeight(22)
        self._copy_btn.clicked.connect(self._copy)
        layout.addWidget(self._copy_btn)

    def set_value(self, value: str) -> None:
        self._value = value
        self._value_label.setText(value)

    def _copy(self) -> None:
        clipboard = QApplication.clipboard()
        if clipboard is not None:
            clipboard.setText(self._value)
