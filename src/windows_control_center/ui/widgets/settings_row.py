from __future__ import annotations

from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QHBoxLayout,
    QLabel,
    QSlider,
    QSpinBox,
    QVBoxLayout,
    QWidget,
)

from windows_control_center.ui.design.tokens import FontSize, Spacing


class SettingsRow(QWidget):
    def __init__(
        self,
        label: str,
        description: str = "",
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self.setAccessibleName(f"Setting: {label}")
        layout = QHBoxLayout(self)
        layout.setContentsMargins(Spacing.MD, Spacing.SM, Spacing.MD, Spacing.SM)
        layout.setSpacing(Spacing.LG)

        text_col = QVBoxLayout()
        text_col.setSpacing(Spacing.XS)

        self._label = QLabel(label)
        lf = self._label.font()
        lf.setPointSize(FontSize.BODY)
        lf.setBold(True)
        self._label.setFont(lf)
        text_col.addWidget(self._label)

        self._description = QLabel(description)
        self._description.setWordWrap(True)
        self._description.setVisible(bool(description))
        df = self._description.font()
        df.setPointSize(FontSize.CAPTION)
        self._description.setFont(df)
        text_col.addWidget(self._description)

        layout.addLayout(text_col, stretch=1)

        self._control_layout = QHBoxLayout()
        self._control_layout.setSpacing(Spacing.SM)
        layout.addLayout(self._control_layout)

    def add_check(self, checked: bool = False) -> QCheckBox:
        cb = QCheckBox()
        cb.setChecked(checked)
        cb.setAccessibleName(self._label.text())
        self._control_layout.addWidget(cb)
        return cb

    def add_combo(self, items: list[str], current: int = 0) -> QComboBox:
        combo = QComboBox()
        combo.addItems(items)
        combo.setCurrentIndex(current)
        combo.setAccessibleName(self._label.text())
        self._control_layout.addWidget(combo)
        return combo

    def add_slider(
        self, minimum: int = 0, maximum: int = 100, value: int = 0
    ) -> QSlider:
        slider = QSlider()
        slider.setRange(minimum, maximum)
        slider.setValue(value)
        slider.setAccessibleName(self._label.text())
        self._control_layout.addWidget(slider)
        return slider

    def add_spinbox(
        self, minimum: int = 0, maximum: int = 100, value: int = 0
    ) -> QSpinBox:
        sb = QSpinBox()
        sb.setRange(minimum, maximum)
        sb.setValue(value)
        sb.setAccessibleName(self._label.text())
        self._control_layout.addWidget(sb)
        return sb

    def add_label(self, text: str = "") -> QLabel:
        lbl = QLabel(text)
        lbl.setAccessibleName(f"{self._label.text()} value")
        lf = lbl.font()
        lf.setPointSize(FontSize.BODY)
        lbl.setFont(lf)
        self._control_layout.addWidget(lbl)
        return lbl
