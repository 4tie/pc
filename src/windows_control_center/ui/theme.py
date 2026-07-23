"""Theme application for Windows Control Center.

Applies light, dark, or system theme to the QApplication palette.
This module must only be imported after a QApplication exists.
"""

from __future__ import annotations

from typing import Literal

from windows_control_center.ui.design.tokens import (
    DARK_COLORS,
    LIGHT_COLORS,
    ThemeColors,
)

ThemeMode = Literal["system", "light", "dark"]


def apply_theme(mode: ThemeMode) -> None:
    """Apply the requested theme to the running QApplication.

    ``"system"`` restores the default OS palette.
    ``"light"`` forces a light palette.
    ``"dark"`` forces a dark palette.

    Must be called after a ``QApplication`` has been created.
    """
    from PySide6.QtGui import QColor, QPalette
    from PySide6.QtWidgets import QApplication

    app = QApplication.instance()
    if not isinstance(app, QApplication):
        return

    if mode == "system":
        app.setPalette(app.style().standardPalette())
        return

    palette = QPalette()

    if mode == "light":
        palette.setColor(QPalette.ColorRole.Window, QColor(245, 245, 245))
        palette.setColor(QPalette.ColorRole.WindowText, QColor(30, 30, 30))
        palette.setColor(QPalette.ColorRole.Base, QColor(255, 255, 255))
        palette.setColor(QPalette.ColorRole.AlternateBase, QColor(235, 235, 235))
        palette.setColor(QPalette.ColorRole.Text, QColor(30, 30, 30))
        palette.setColor(QPalette.ColorRole.Button, QColor(225, 225, 225))
        palette.setColor(QPalette.ColorRole.ButtonText, QColor(30, 30, 30))
        palette.setColor(QPalette.ColorRole.Highlight, QColor(0, 120, 212))
        palette.setColor(QPalette.ColorRole.HighlightedText, QColor(255, 255, 255))
        palette.setColor(QPalette.ColorRole.Link, QColor(0, 99, 177))
        palette.setColor(QPalette.ColorRole.ToolTipBase, QColor(255, 255, 220))
        palette.setColor(QPalette.ColorRole.ToolTipText, QColor(30, 30, 30))
    elif mode == "dark":
        palette.setColor(QPalette.ColorRole.Window, QColor(32, 32, 32))
        palette.setColor(QPalette.ColorRole.WindowText, QColor(220, 220, 220))
        palette.setColor(QPalette.ColorRole.Base, QColor(20, 20, 20))
        palette.setColor(QPalette.ColorRole.AlternateBase, QColor(45, 45, 45))
        palette.setColor(QPalette.ColorRole.Text, QColor(220, 220, 220))
        palette.setColor(QPalette.ColorRole.Button, QColor(53, 53, 53))
        palette.setColor(QPalette.ColorRole.ButtonText, QColor(220, 220, 220))
        palette.setColor(QPalette.ColorRole.Highlight, QColor(0, 120, 212))
        palette.setColor(QPalette.ColorRole.HighlightedText, QColor(255, 255, 255))
        palette.setColor(QPalette.ColorRole.Link, QColor(86, 156, 214))
        palette.setColor(QPalette.ColorRole.ToolTipBase, QColor(53, 53, 53))
        palette.setColor(QPalette.ColorRole.ToolTipText, QColor(220, 220, 220))
        palette.setColor(
            QPalette.ColorGroup.Disabled,
            QPalette.ColorRole.WindowText,
            QColor(127, 127, 127),
        )
        palette.setColor(
            QPalette.ColorGroup.Disabled,
            QPalette.ColorRole.Text,
            QColor(127, 127, 127),
        )
        palette.setColor(
            QPalette.ColorGroup.Disabled,
            QPalette.ColorRole.ButtonText,
            QColor(127, 127, 127),
        )

    app.setPalette(palette)


def get_theme_colors(mode: str) -> ThemeColors:
    """Return the ``ThemeColors`` dataclass for the given mode.

    ``"system"`` returns the light palette.
    """
    if mode == "dark":
        return DARK_COLORS
    return LIGHT_COLORS


def color_for_risk(level: str) -> tuple[int, int, int]:
    """Return the RGB tuple for a risk level string.

    Valid levels: ``"read_only"``, ``"low"``, ``"moderate"``,
    ``"high"``, ``"critical"``.  Unknown levels return the
    read-only color.
    """
    mapping: dict[str, tuple[int, int, int]] = {
        "read_only": LIGHT_COLORS.risk_read_only,
        "low": LIGHT_COLORS.risk_low,
        "moderate": LIGHT_COLORS.risk_moderate,
        "high": LIGHT_COLORS.risk_high,
        "critical": LIGHT_COLORS.risk_critical,
    }
    return mapping.get(level, LIGHT_COLORS.risk_read_only)


def color_for_status(status: str) -> tuple[int, int, int]:
    """Return the RGB tuple for a status string.

    Recognized statuses: ``"running"``, ``"stopped"``,
    ``"warning"``, ``"ok"``, ``"error"``.  Unknown statuses
    return the info color.
    """
    mapping: dict[str, tuple[int, int, int]] = {
        "running": LIGHT_COLORS.success,
        "stopped": LIGHT_COLORS.text_secondary,
        "warning": LIGHT_COLORS.warning,
        "ok": LIGHT_COLORS.success,
        "error": LIGHT_COLORS.error,
    }
    return mapping.get(status, LIGHT_COLORS.info)
