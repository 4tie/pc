from __future__ import annotations

from PySide6.QtGui import QColor, QPainter, QPen
from PySide6.QtWidgets import (
    QGraphicsDropShadowEffect,
    QHBoxLayout,
    QLabel,
    QVBoxLayout,
    QWidget,
)

from windows_control_center.ui.design.tokens import (
    BorderRadius,
    FontSize,
    Spacing,
)
from windows_control_center.ui.widgets.sparkline_chart import SparklineChart


class MetricCard(QWidget):
    def __init__(
        self,
        title: str,
        value: str = "\u2014",
        subtitle: str = "",
        status_color: tuple[int, int, int] | None = None,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self.setAccessibleName(f"{title} metric card")
        self._status_color = status_color
        self.setMinimumWidth(160)

        self.setStyleSheet(
            f"MetricCard {{ background-color: palette(base); "
            f"border: 1px solid palette(midlight); border-radius: {BorderRadius.XL}px; "
            f"padding: {Spacing.MD}px; }}"
            "MetricCard:hover { border-color: palette(highlight); }"
        )

        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(12)
        shadow.setOffset(0, 1)
        shadow.setColor(QColor(0, 0, 0, 25))
        self.setGraphicsEffect(shadow)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(Spacing.MD, Spacing.MD, Spacing.MD, Spacing.MD)
        layout.setSpacing(Spacing.XS)

        self._title_label = QLabel(title)
        self._title_label.setAccessibleName("Metric title")
        tf = self._title_label.font()
        tf.setPointSize(FontSize.CAPTION)
        self._title_label.setFont(tf)
        self._title_label.setStyleSheet("color: palette(mid);")
        layout.addWidget(self._title_label)

        val_row = QHBoxLayout()
        val_row.setSpacing(Spacing.SM)

        if status_color is not None:
            self._status_dot = _StatusDot(status_color)
            val_row.addWidget(self._status_dot)

        self._value_label = QLabel(value)
        self._value_label.setAccessibleName(f"{title} value")
        vf = self._value_label.font()
        vf.setPointSize(FontSize.HEADING)
        vf.setBold(True)
        self._value_label.setFont(vf)
        val_row.addWidget(self._value_label)
        val_row.addStretch()
        layout.addLayout(val_row)

        self._subtitle_label = QLabel(subtitle)
        self._subtitle_label.setAccessibleName("Metric subtitle")
        sf = self._subtitle_label.font()
        sf.setPointSize(FontSize.CAPTION)
        self._subtitle_label.setFont(sf)
        self._subtitle_label.setStyleSheet("color: palette(mid);")
        self._subtitle_label.setVisible(bool(subtitle))
        layout.addWidget(self._subtitle_label)

        self._sparkline = SparklineChart(self)
        self._sparkline.setVisible(False)
        layout.addWidget(self._sparkline)

    def set_value(self, value: str) -> None:
        self._value_label.setText(value)

    def set_subtitle(self, text: str) -> None:
        self._subtitle_label.setText(text)
        self._subtitle_label.setVisible(bool(text))

    def set_status_color(self, color: tuple[int, int, int] | None) -> None:
        self._status_color = color
        if hasattr(self, "_status_dot"):
            if color is not None:
                self._status_dot.set_color(color)
                self._status_dot.setVisible(True)
            else:
                self._status_dot.setVisible(False)

    def set_series(self, values: list[float] | None, *, color: tuple[int, int, int] | None = None) -> None:
        self._sparkline.set_series(values)
        if color is not None:
            self._sparkline.set_color(color)
        elif self._status_color is not None:
            self._sparkline.set_color(self._status_color)


class _StatusDot(QWidget):
    def __init__(self, color: tuple[int, int, int], parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._color = QColor(*color)
        self.setFixedSize(8, 8)
        self.setAccessibleName("Status indicator")

    def set_color(self, color: tuple[int, int, int]) -> None:
        self._color = QColor(*color)
        self.update()

    def paintEvent(self, event: object) -> None:  # noqa: N802
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setBrush(self._color)
        painter.setPen(QPen(self._color, 0))
        painter.drawEllipse(0, 0, self.width(), self.height())
