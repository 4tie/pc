"""Error view shown when a module's view factory raises an exception.

This view is displayed in place of a failed module's page.  It provides
the user with a correlation ID to include in bug reports and does not
expose the raw exception traceback.
"""

from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtGui import QClipboard, QGuiApplication
from PySide6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from windows_control_center.modules.registry import ModuleDescriptor


class ErrorModuleView(QWidget):
    """View shown when a module failed to load.

    Presents a clear, non-technical message with the correlation ID needed
    for diagnostics.  Provides a button to copy the ID to the clipboard.
    """

    def __init__(
        self,
        descriptor: ModuleDescriptor,
        correlation_id: str,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self._correlation_id = correlation_id
        self.setAccessibleName(f"{descriptor.display_name} — failed to load")
        self._build_ui(descriptor)

    def _build_ui(self, descriptor: ModuleDescriptor) -> None:
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.setSpacing(12)
        layout.setContentsMargins(40, 40, 40, 40)

        name_label = QLabel(descriptor.display_name)
        name_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        name_font = name_label.font()
        name_font.setPointSize(18)
        name_font.setBold(True)
        name_label.setFont(name_font)

        error_label = QLabel("This module could not be loaded due to an internal error.")
        error_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        error_label.setWordWrap(True)
        error_label.setAccessibleName("Module load error description")

        action_label = QLabel(
            "Please report this issue and include the correlation ID below."
        )
        action_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        action_label.setWordWrap(True)

        id_label = QLabel(f"Correlation ID: {self._correlation_id}")
        id_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        id_font = id_label.font()
        id_font.setFamily("Courier New")
        id_label.setFont(id_font)
        id_label.setAccessibleName("Correlation ID")
        id_label.setTextInteractionFlags(
            Qt.TextInteractionFlag.TextSelectableByMouse
            | Qt.TextInteractionFlag.TextSelectableByKeyboard
        )

        copy_btn = QPushButton("Copy Correlation ID")
        copy_btn.setFixedWidth(200)
        copy_btn.setAccessibleName("Copy correlation ID to clipboard")
        copy_btn.clicked.connect(self._copy_correlation_id)

        btn_row = QHBoxLayout()
        btn_row.setAlignment(Qt.AlignmentFlag.AlignCenter)
        btn_row.addWidget(copy_btn)

        layout.addStretch()
        layout.addWidget(name_label)
        layout.addWidget(error_label)
        layout.addWidget(action_label)
        layout.addSpacing(8)
        layout.addWidget(id_label)
        layout.addLayout(btn_row)
        layout.addStretch()

    def _copy_correlation_id(self) -> None:
        clipboard: QClipboard | None = QGuiApplication.clipboard()
        if clipboard is not None:
            clipboard.setText(self._correlation_id)
