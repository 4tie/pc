from __future__ import annotations

from collections.abc import Sequence

from PySide6.QtGui import QColor, QPainter, QPen
from PySide6.QtWidgets import QWidget


class SparklineChart(QWidget):
    """A tiny sparkline widget for dashboard metric trends."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._series: list[float] = []
        self._color: tuple[int, int, int] = (16, 124, 16)
        self.setMinimumHeight(30)
        self.setMaximumHeight(42)
        self.setContentsMargins(0, 0, 0, 0)
        self.setVisible(False)

    def set_series(self, values: Sequence[float] | None) -> None:
        self._series = [float(v) for v in values or []]
        self.setVisible(bool(self._series))
        self.update()

    def series(self) -> list[float]:
        return list(self._series)

    def set_color(self, color: tuple[int, int, int]) -> None:
        self._color = color
        self.update()

    def color(self) -> tuple[int, int, int]:
        return self._color

    def paintEvent(self, event: object) -> None:  # noqa: N802
        if not self._series:
            return

        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setPen(QPen(QColor(*self._color), 1))

        width = max(1, self.width())
        height = max(1, self.height())
        if len(self._series) == 1:
            x = width // 2
            y = max(1, height // 2)
            painter.drawLine(x, y, x, y)
            return

        values = self._series
        min_value = min(values)
        max_value = max(values)
        if max_value == min_value:
            max_value = min_value + 1.0

        step = width / max(1, len(values) - 1)
        points: list[tuple[int, int]] = []
        for index, value in enumerate(values):
            x = int(index * step)
            span = max_value - min_value
            normalized = (value - min_value) / span
            y = int(height - (normalized * (height - 2)) - 1)
            points.append((x, y))

        for index in range(1, len(points)):
            x1, y1 = points[index - 1]
            x2, y2 = points[index]
            painter.drawLine(x1, y1, x2, y2)
