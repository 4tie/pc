from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QLabel, QWidget

from windows_control_center.ui.design.tokens import BorderRadius, FontSize, Spacing


class HealthBadge(QLabel):
    def __init__(
        self, healthy: bool = True, text: str = "", parent: QWidget | None = None
    ) -> None:
        super().__init__(parent)
        self.setAccessibleName("Health badge")
        lf = self.font()
        lf.setPointSize(FontSize.CAPTION)
        lf.setBold(True)
        self.setFont(lf)
        self.setFixedHeight(20)
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setMargin(Spacing.XS)
        self.set_health(healthy, text)

    def set_health(self, healthy: bool, text: str = "") -> None:
        self._healthy = healthy
        if text:
            self.setText(text)
        elif healthy:
            self.setText("Healthy")
        else:
            self.setText("Degraded")
        self._apply_style()

    def _apply_style(self) -> None:
        if self._healthy:
            r, g, b = 16, 124, 16
        else:
            r, g, b = 202, 135, 0
        self.setStyleSheet(
            f"QLabel {{ color: rgb({r},{g},{b}); "
            f"background-color: rgba({r},{g},{b},25); "
            f"border: 1px solid rgba({r},{g},{b},80); "
            f"border-radius: {BorderRadius.SM}px; "
            f"padding: 1px {Spacing.SM}px; }}"
        )
