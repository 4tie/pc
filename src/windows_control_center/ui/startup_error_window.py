"""Startup error window.

Displayed instead of the main window when the bootstrap sequence fails.
Provides the user with enough information to diagnose and report the
problem without exposing raw exception tracebacks.
"""

from __future__ import annotations

import subprocess
from pathlib import Path
from typing import Any

import structlog
from PySide6.QtCore import Qt
from PySide6.QtGui import QClipboard, QGuiApplication
from PySide6.QtWidgets import (
    QDialog,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

_log: Any = structlog.get_logger(__name__)


class StartupErrorWindow(QDialog):
    """Modal dialog shown when the application fails to start.

    Provides:
    - Clear human-readable explanation of what went wrong
    - Correlation ID for matching the log entry
    - Button to open the logs folder
    - Button to copy all diagnostic information to the clipboard
    - Button to exit the application
    """

    def __init__(
        self,
        title: str,
        explanation: str,
        correlation_id: str,
        suggested_action: str = "",
        technical_details: str = "",
        logs_dir: Path | None = None,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self._correlation_id = correlation_id
        self._logs_dir = logs_dir
        self._explanation = explanation
        self._technical_details = technical_details

        self.setWindowTitle("Windows Control Center — Startup Error")
        self.setWindowFlags(
            Qt.WindowType.Dialog | Qt.WindowType.WindowTitleHint
        )
        self.setMinimumWidth(520)
        self.setMinimumHeight(320)
        self.setAccessibleName("Startup error dialog")

        self._build_ui(title, explanation, suggested_action, correlation_id)

    def _build_ui(
        self,
        title: str,
        explanation: str,
        suggested_action: str,
        correlation_id: str,
    ) -> None:
        layout = QVBoxLayout(self)
        layout.setSpacing(14)
        layout.setContentsMargins(24, 20, 24, 20)

        title_lbl = QLabel(title)
        title_font = title_lbl.font()
        title_font.setPointSize(14)
        title_font.setBold(True)
        title_lbl.setFont(title_font)
        title_lbl.setAccessibleName("Error title")
        layout.addWidget(title_lbl)

        explanation_lbl = QLabel(explanation)
        explanation_lbl.setWordWrap(True)
        explanation_lbl.setAccessibleName("Error explanation")
        layout.addWidget(explanation_lbl)

        if suggested_action:
            action_lbl = QLabel(f"Suggested action: {suggested_action}")
            action_lbl.setWordWrap(True)
            action_lbl.setAccessibleName("Suggested action")
            layout.addWidget(action_lbl)

        id_lbl = QLabel(f"Correlation ID: {correlation_id}")
        id_font = id_lbl.font()
        id_font.setFamily("Courier New")
        id_lbl.setFont(id_font)
        id_lbl.setTextInteractionFlags(
            Qt.TextInteractionFlag.TextSelectableByMouse
            | Qt.TextInteractionFlag.TextSelectableByKeyboard
        )
        id_lbl.setAccessibleName("Correlation ID")
        layout.addWidget(id_lbl)

        layout.addStretch()

        # Button row
        btn_row = QHBoxLayout()
        btn_row.setSpacing(8)

        open_logs_btn = QPushButton("Open Logs Folder")
        open_logs_btn.setAccessibleName("Open the application logs folder")
        open_logs_btn.clicked.connect(self._open_logs)
        btn_row.addWidget(open_logs_btn)

        copy_btn = QPushButton("Copy Diagnostic Info")
        copy_btn.setAccessibleName("Copy diagnostic information to clipboard")
        copy_btn.clicked.connect(self._copy_diagnostics)
        btn_row.addWidget(copy_btn)

        btn_row.addStretch()

        exit_btn = QPushButton("Exit Application")
        exit_btn.setAccessibleName("Exit the application")
        exit_btn.setDefault(True)
        exit_btn.clicked.connect(self.reject)
        btn_row.addWidget(exit_btn)

        layout.addLayout(btn_row)

    # ------------------------------------------------------------------
    # Slots
    # ------------------------------------------------------------------

    def _open_logs(self) -> None:
        logs_path = self._logs_dir or (
            Path.home() / ".windows_control_center" / "logs"
        )
        logs_path.mkdir(parents=True, exist_ok=True)
        try:
            import os

            if os.name == "nt":
                os.startfile(str(logs_path))  # type: ignore[attr-defined]
            else:
                subprocess.Popen(["xdg-open", str(logs_path)])  # noqa: S603, S607
        except Exception as exc:  # noqa: BLE001
            _log.error("open_logs_failed", path=str(logs_path), error=str(exc))

    def _copy_diagnostics(self) -> None:
        text = (
            f"Application: Windows Control Center\n"
            f"Correlation ID: {self._correlation_id}\n"
            f"Explanation: {self._explanation}\n"
        )
        if self._technical_details:
            text += f"Technical details: {self._technical_details}\n"

        clipboard: QClipboard | None = QGuiApplication.clipboard()
        if clipboard is not None:
            clipboard.setText(text)
