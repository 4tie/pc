from __future__ import annotations

from PySide6.QtCore import QEasingCurve, QPropertyAnimation, Qt
from PySide6.QtGui import QColor, QPainter, QPen
from PySide6.QtWidgets import QLabel, QVBoxLayout, QWidget

from windows_control_center.ui.design.tokens import BorderRadius, Spacing


class AnimatedStatusTile(QWidget):
    def __init__(self, title: str, value: str = "—", parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setAccessibleName(f"{title} status tile")
        self._title = title
        self._value = value
        self._color = QColor(76, 163, 228)

        self.setStyleSheet(
            f"AnimatedStatusTile {{ background-color: palette(alternateBase); "
            f"border: 1px solid palette(mid); border-radius: {BorderRadius.XL}px; }}"
        )

        layout = QVBoxLayout(self)
        layout.setContentsMargins(Spacing.MD, Spacing.MD, Spacing.MD, Spacing.MD)
        layout.setSpacing(Spacing.SM)

        self._title_label = QLabel(title)
        self._title_label.setStyleSheet("color: palette(text); font-weight: 600;")
        self._title_label.setFont(self._title_label.font())
        layout.addWidget(self._title_label)

        self._value_label = QLabel(value)
        self._value_label.setStyleSheet("color: palette(link); font-size: 18pt; font-weight: 700;")
        layout.addWidget(self._value_label)

        self._pulse = _PulseIndicator(self._color)
        layout.addWidget(self._pulse, 0, Qt.AlignmentFlag.AlignRight)

    def set_value(self, value: str) -> None:
        self._value = value
        self._value_label.setText(value)

    def set_status_color(self, color: tuple[int, int, int]) -> None:
        self._color = QColor(*color)
        self._pulse.set_color(self._color)

    def animate_in(self) -> None:
        animation = QPropertyAnimation(self, b"windowOpacity")
        animation.setDuration(220)
        animation.setStartValue(0.0)
        animation.setEndValue(1.0)
        animation.setEasingCurve(QEasingCurve.Type.OutCubic)
        animation.start()


class _PulseIndicator(QWidget):
    def __init__(self, color: QColor, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._color = color
        self.setFixedSize(10, 10)

    def set_color(self, color: QColor) -> None:
        self._color = color
        self.update()

    def paintEvent(self, event: object) -> None:  # noqa: N802
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setBrush(self._color)
        painter.setPen(QPen(self._color, 0))
        painter.drawEllipse(0, 0, self.width(), self.height())
