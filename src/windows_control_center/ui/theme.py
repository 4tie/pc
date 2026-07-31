"""Theme application for Windows Control Center.

Applies light, dark, or system theme to the QApplication palette.
This module must only be imported after a QApplication exists.
"""

from __future__ import annotations

from typing import Literal

from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QPalette
from PySide6.QtWidgets import QApplication

from windows_control_center.ui.design.tokens import (
    DARK_COLORS,
    LIGHT_COLORS,
    BorderRadius,
    ThemeColors,
)

ThemeMode = Literal["system", "light", "dark"]


def build_application_stylesheet(mode: ThemeMode) -> str:
    """Return a polished global stylesheet for the requested theme mode."""
    colors = get_theme_colors(mode)
    return f"""
    QMainWindow {{
        background-color: rgb{colors.window_bg};
        color: rgb{colors.window_text};
        border: 1px solid rgb{colors.border_subtle};
    }}
    QWidget {{
        color: rgb{colors.text_primary};
        selection-background-color: rgb{colors.accent};
        selection-color: rgb{colors.text_on_accent};
    }}
    QScrollArea {{
        background-color: transparent;
    }}
    QPushButton {{
        background-color: rgb{colors.surface};
        color: rgb{colors.text_primary};
        border: 1px solid rgb{colors.border};
        border-radius: {BorderRadius.LG}px;
        padding: 6px 10px;
        min-height: 32px;
    }}
    QPushButton:hover {{
        background-color: rgb{colors.surface_hover};
        border-color: rgb{colors.accent};
    }}
    QPushButton:pressed {{
        background-color: rgb{colors.accent};
        color: rgb{colors.text_on_accent};
    }}
    QPushButton:checked {{
        background-color: rgb{colors.surface_selected};
        color: rgb{colors.sidebar_selected_text};
        border-color: rgb{colors.accent};
    }}
    QPushButton:disabled {{
        background-color: rgb{colors.surface_alt};
        color: rgb{colors.text_disabled};
        border-color: rgb{colors.border_subtle};
    }}
    QToolButton {{
        background-color: transparent;
        color: rgb{colors.text_primary};
        border: none;
        padding: 6px 8px;
    }}
    QToolButton:hover {{
        background-color: rgb{colors.surface_hover};
    }}
    QLineEdit, QComboBox, QTextEdit, QPlainTextEdit {{
        background-color: rgb{colors.input_bg};
        color: rgb{colors.text_primary};
        border: 1px solid rgb{colors.input_border};
        border-radius: {BorderRadius.MD}px;
        padding: 6px 8px;
    }}
    QLineEdit:hover, QComboBox:hover, QTextEdit:hover, QPlainTextEdit:hover {{
        border-color: rgb{colors.input_focus_border};
    }}
    QLineEdit:focus, QComboBox:focus, QTextEdit:focus, QPlainTextEdit:focus {{
        border-color: rgb{colors.input_focus_border};
    }}
    QLineEdit:disabled, QComboBox:disabled, QTextEdit:disabled, QPlainTextEdit:disabled {{
        background-color: rgb{colors.surface_alt};
        color: rgb{colors.text_disabled};
    }}
    QScrollBar:vertical, QScrollBar:horizontal {{
        background: rgb{colors.scrollbar_bg};
        border-radius: 6px;
    }}
    QScrollBar::handle:vertical, QScrollBar::handle:horizontal {{
        background: rgb{colors.scrollbar_handle};
        min-height: 24px;
        border-radius: 6px;
    }}
    QScrollBar::handle:vertical:hover, QScrollBar::handle:horizontal:hover {{
        background: rgb{colors.accent};
    }}
    QScrollBar::add-line, QScrollBar::sub-line, QScrollBar::add-page, QScrollBar::sub-page {{
        background: transparent;
        height: 0px;
    }}
    QToolTip {{
        background-color: rgb{colors.tooltip_bg};
        color: rgb{colors.tooltip_text};
        border: 1px solid rgb{colors.border};
        border-radius: 4px;
        padding: 4px;
    }}
    QStatusBar {{
        background-color: rgb{colors.status_bar_bg};
        color: rgb{colors.status_bar_text};
        border-top: 1px solid rgb{colors.border_subtle};
        padding: 2px 8px;
    }}
    QHeaderView::section {{
        background-color: rgb{colors.surface_alt};
        color: rgb{colors.text_secondary};
        padding: 8px;
        border: 1px solid rgb{colors.border_subtle};
        font-weight: 600;
    }}
    QTableView {{
        background-color: rgb{colors.surface};
        alternate-background-color: rgb{colors.surface_alt};
        gridline-color: rgb{colors.border_subtle};
        selection-background-color: rgb{colors.accent};
        selection-color: rgb{colors.text_on_accent};
        border: 1px solid rgb{colors.border};
        border-radius: {BorderRadius.MD}px;
    }}
    QTableView::item {{
        padding: 6px 8px;
    }}
    QTableView::item:selected {{
        background-color: rgb{colors.accent};
        color: rgb{colors.text_on_accent};
    }}
    QTableView::item:hover {{
        background-color: rgb{colors.surface_hover};
    }}
    QMenu {{
        background-color: rgb{colors.surface};
        color: rgb{colors.text_primary};
        border: 1px solid rgb{colors.border};
        padding: 4px;
    }}
    QMenu::item {{
        padding: 6px 16px;
    }}
    QMenu::separator {{
        height: 1px;
        background: rgb{colors.border_subtle};
        margin: 4px 0;
    }}
    AnimatedStatusTile,
    MetricCard,
    KeyValuePanel,
    ErrorState,
    PageHeader,
    SectionHeader,
    CopyableValue,
    SettingsRow {{
        background-color: rgb{colors.surface};
        border: 1px solid rgb{colors.border_subtle};
        border-radius: {BorderRadius.LG}px;
    }}
    AnimatedStatusTile:hover,
    MetricCard:hover,
    KeyValuePanel:hover,
    CopyableValue:hover {{
        border-color: rgb{colors.accent};
    }}
    QLabel {{
        color: rgb{colors.text_primary};
    }}
    QFrame {{
        background-color: transparent;
    }}
    """


def apply_theme(mode: ThemeMode) -> None:
    """Apply the requested theme to the running QApplication.

    ``"system"`` restores the default OS palette.
    ``"light"`` forces a light palette.
    ``"dark"`` forces a dark palette.

    Must be called after a ``QApplication`` has been created.
    """
    app = QApplication.instance()
    if not isinstance(app, QApplication):
        return

    app.setStyle("Fusion")

    if mode == "system":
        palette = app.style().standardPalette()
        resolved_mode = "dark" if app.styleHints().colorScheme() == Qt.ColorScheme.Dark else "light"
    elif mode == "dark":
        palette = QPalette()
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
        resolved_mode = "dark"
    else:
        palette = QPalette()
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
        resolved_mode = "light"

    app.setPalette(palette)
    app.setStyleSheet(build_application_stylesheet(resolved_mode))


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
