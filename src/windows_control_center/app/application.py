"""QApplication subclass for Windows Control Center.

This module is only imported on Windows when PySide6 is available.
The bootstrap guards the import so that non-Windows environments can
complete infrastructure initialization without requiring Qt.
"""

from __future__ import annotations

import sys
from typing import TYPE_CHECKING

from windows_control_center import __app_name__, __org_name__, __version__

if TYPE_CHECKING:
    from PySide6.QtWidgets import QApplication


def create_application() -> QApplication:
    """Create, configure, and return the QApplication instance.

    Must be called before any Qt widget is created.
    Raises ImportError if PySide6 is not installed.
    """
    from PySide6.QtWidgets import QApplication as _QApplication

    class WccApplication(_QApplication):
        """Windows Control Center QApplication subclass."""

        def __init__(self) -> None:
            super().__init__(sys.argv)
            self.setApplicationName(__app_name__)
            self.setApplicationVersion(__version__)
            self.setOrganizationName(__org_name__)

    return WccApplication()
