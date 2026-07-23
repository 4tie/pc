"""QApplication subclass for Windows Control Center.

This module is only imported on Windows when PySide6 is available.
The bootstrap guards the import so that non-Windows environments can
complete infrastructure initialization without requiring Qt.
"""

from __future__ import annotations

import sys
from typing import TYPE_CHECKING, Literal

from windows_control_center import __app_name__, __org_name__, __version__

if TYPE_CHECKING:
    from PySide6.QtWidgets import QApplication


def create_application() -> QApplication:
    """Create, configure, and return the QApplication instance.

    Sets up high-DPI scaling and basic application metadata.
    Must be called before any Qt widget is created.
    Raises ImportError if PySide6 is not installed.
    """
    from PySide6.QtCore import Qt
    from PySide6.QtWidgets import QApplication as _QApplication

    # High-DPI: let Qt scale automatically (Qt 6 default, but be explicit)
    _QApplication.setHighDpiScaleFactorRoundingPolicy(
        Qt.HighDpiScaleFactorRoundingPolicy.PassThrough
    )

    class WccApplication(_QApplication):
        """Windows Control Center QApplication subclass."""

        def __init__(self) -> None:
            super().__init__(sys.argv)
            self.setApplicationName(__app_name__)
            self.setApplicationVersion(__version__)
            self.setOrganizationName(__org_name__)

    return WccApplication()


def apply_initial_theme(mode: Literal["system", "light", "dark"]) -> None:
    """Apply the configured theme to the running QApplication.

    Must be called after ``create_application()``.
    """
    from windows_control_center.ui.theme import apply_theme

    apply_theme(mode)
