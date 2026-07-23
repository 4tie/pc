"""Home page view.

Displayed when the user selects the Home module.  Shows application
identity information and a brief description.  Contains no fake metrics
or placeholder action buttons.
"""

from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QLabel, QVBoxLayout, QWidget

from windows_control_center import __app_name__, __version__


class HomeView(QWidget):
    """Home page showing application identity and version."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setAccessibleName("Home")
        self._build_ui()

    def _build_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.setSpacing(16)
        layout.setContentsMargins(60, 60, 60, 60)

        title = QLabel(__app_name__)
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title_font = title.font()
        title_font.setPointSize(26)
        title_font.setBold(True)
        title.setFont(title_font)
        title.setAccessibleName("Application name")

        version = QLabel(f"Version {__version__}")
        version.setAlignment(Qt.AlignmentFlag.AlignCenter)
        version_font = version.font()
        version_font.setPointSize(11)
        version.setFont(version_font)
        version.setAccessibleName("Application version")

        description = QLabel(
            "A professional Windows desktop system management application.\n\n"
            "Use the navigation on the left to access available tools.\n"
            "Modules marked as upcoming will be delivered in later phases."
        )
        description.setAlignment(Qt.AlignmentFlag.AlignCenter)
        description.setWordWrap(True)
        desc_font = description.font()
        desc_font.setPointSize(10)
        description.setFont(desc_font)
        description.setAccessibleName("Application description")

        hint = QLabel("Select Settings to configure the application.")
        hint.setAlignment(Qt.AlignmentFlag.AlignCenter)
        hint_font = hint.font()
        hint_font.setPointSize(9)
        hint.setFont(hint_font)
        hint.setAccessibleName("Navigation hint")

        layout.addStretch()
        layout.addWidget(title)
        layout.addWidget(version)
        layout.addSpacing(24)
        layout.addWidget(description)
        layout.addSpacing(16)
        layout.addWidget(hint)
        layout.addStretch()
