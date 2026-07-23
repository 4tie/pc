from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QLabel, QWidget

from windows_control_center.ui.design.tokens import BorderRadius, FontSize, Spacing
from windows_control_center.ui.theme import color_for_risk


class RiskBadge(QLabel):
    def __init__(self, level: str = "read_only", parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._level = level
        self.setAccessibleName(f"Risk badge: {level}")
        lf = self.font()
        lf.setPointSize(FontSize.CAPTION)
        lf.setBold(True)
        self.setFont(lf)
        self.setFixedHeight(20)
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setMargin(Spacing.XS)
        self._apply_style()

    def set_level(self, level: str) -> None:
        self._level = level
        self.setAccessibleName(f"Risk badge: {level}")
        self._apply_style()

    def _apply_style(self) -> None:
        r, g, b = color_for_risk(self._level)
        labels = {
            "read_only": "Read Only",
            "low": "Low",
            "moderate": "Moderate",
            "high": "High",
            "critical": "Critical",
        }
        self.setText(labels.get(self._level, self._level))
        self.setStyleSheet(
            f"QLabel {{ color: rgb({r},{g},{b}); "
            f"background-color: rgba({r},{g},{b},25); "
            f"border: 1px solid rgba({r},{g},{b},80); "
            f"border-radius: {BorderRadius.SM}px; "
            f"padding: 1px {Spacing.SM}px; }}"
        )
