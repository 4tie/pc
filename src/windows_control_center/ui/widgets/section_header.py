from __future__ import annotations

from PySide6.QtWidgets import QFrame, QLabel, QVBoxLayout, QWidget

from windows_control_center.ui.design.tokens import FontSize, Spacing


class SectionHeader(QWidget):
    def __init__(self, title: str, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setAccessibleName(f"{title} section header")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, Spacing.MD, 0, Spacing.SM)
        layout.setSpacing(Spacing.XS)

        label = QLabel(title)
        label.setAccessibleName("Section title")
        lf = label.font()
        lf.setPointSize(FontSize.SUBHEADING)
        lf.setBold(True)
        label.setFont(lf)
        layout.addWidget(label)

        line = QFrame()
        line.setFrameShape(QFrame.Shape.HLine)
        line.setFrameShadow(QFrame.Shadow.Sunken)
        layout.addWidget(line)
