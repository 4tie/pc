"""Settings page — foundational application settings.

Covers only the settings available in Phase 1:
- Theme selection (system / light / dark)
- Start minimised option
- Confirm before exiting with active tasks
- Log level (advanced mode)
- Open logs directory
- Reset UI layout
- Application version information

Module-specific settings are not implemented here; they belong to their
respective modules in later phases.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import structlog
from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QFormLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QScrollArea,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)

from windows_control_center import __app_name__, __version__

_log: Any = structlog.get_logger(__name__)


class SettingsView(QWidget):
    """Foundational application settings page.

    Emits ``settings_changed`` when the user modifies any setting so that
    the main window or bootstrap layer can persist the change.

    Callers must connect to ``settings_changed`` and handle persistence
    themselves — this view reads the current values but does not write config.
    """

    # Emitted with (key, new_value) whenever a setting changes.
    settings_changed = Signal(str, object)

    def __init__(
        self,
        *,
        current_theme: str = "system",
        start_minimized: bool = False,
        confirm_exit_with_active_tasks: bool = True,
        log_level: str = "INFO",
        logs_dir: Path | None = None,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self._logs_dir = logs_dir
        self.setAccessibleName("Settings")
        self._build_ui(
            current_theme=current_theme,
            start_minimized=start_minimized,
            confirm_exit_with_active_tasks=confirm_exit_with_active_tasks,
            log_level=log_level,
        )

    # ------------------------------------------------------------------
    # UI construction
    # ------------------------------------------------------------------

    def _build_ui(
        self,
        *,
        current_theme: str,
        start_minimized: bool,
        confirm_exit_with_active_tasks: bool,
        log_level: str,
    ) -> None:
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)

        # Scrollable content
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(scroll.Shape.NoFrame)
        outer.addWidget(scroll)

        container = QWidget()
        scroll.setWidget(container)

        layout = QVBoxLayout(container)
        layout.setContentsMargins(32, 24, 32, 24)
        layout.setSpacing(20)
        layout.setAlignment(Qt.AlignmentFlag.AlignTop)

        # Page title
        title = QLabel("Settings")
        title_font = title.font()
        title_font.setPointSize(16)
        title_font.setBold(True)
        title.setFont(title_font)
        title.setAccessibleName("Settings page title")
        layout.addWidget(title)

        # Appearance group
        layout.addWidget(self._build_appearance_group(current_theme))

        # Behaviour group
        layout.addWidget(
            self._build_behaviour_group(start_minimized, confirm_exit_with_active_tasks)
        )

        # Advanced group
        layout.addWidget(self._build_advanced_group(log_level))

        # About group
        layout.addWidget(self._build_about_group())

        layout.addStretch()

    def _build_appearance_group(self, current_theme: str) -> QGroupBox:
        group = QGroupBox("Appearance")
        form = QFormLayout(group)
        form.setRowWrapPolicy(QFormLayout.RowWrapPolicy.DontWrapRows)
        form.setHorizontalSpacing(20)
        form.setVerticalSpacing(10)

        self._theme_combo = QComboBox()
        self._theme_combo.addItem("Follow system setting", "system")
        self._theme_combo.addItem("Light", "light")
        self._theme_combo.addItem("Dark", "dark")
        self._theme_combo.setAccessibleName("Theme selector")
        self._theme_combo.setToolTip("Select the application colour theme.")

        # Set current value
        for i in range(self._theme_combo.count()):
            if self._theme_combo.itemData(i) == current_theme:
                self._theme_combo.setCurrentIndex(i)
                break

        self._theme_combo.currentIndexChanged.connect(self._on_theme_changed)
        form.addRow("Theme:", self._theme_combo)

        # Language selector — labelled as preview-only; not functionally active in Phase 1
        self._language_combo = QComboBox()
        self._language_combo.addItem("English (en)", "en")
        self._language_combo.setEnabled(False)
        self._language_combo.setToolTip(
            "Additional language support will be available in a later phase."
        )
        self._language_combo.setAccessibleName("Language selector (not yet active)")
        form.addRow("Language:", self._language_combo)

        lang_note = QLabel("Language selection will be active in a later phase.")
        lang_note_font = lang_note.font()
        lang_note_font.setPointSize(8)
        lang_note.setFont(lang_note_font)
        form.addRow("", lang_note)

        return group

    def _build_behaviour_group(
        self, start_minimized: bool, confirm_exit: bool
    ) -> QGroupBox:
        group = QGroupBox("Behaviour")
        form = QFormLayout(group)
        form.setRowWrapPolicy(QFormLayout.RowWrapPolicy.DontWrapRows)
        form.setHorizontalSpacing(20)
        form.setVerticalSpacing(10)

        self._start_minimized_cb = QCheckBox()
        self._start_minimized_cb.setChecked(start_minimized)
        self._start_minimized_cb.setAccessibleName("Start minimised to system tray")
        self._start_minimized_cb.setToolTip(
            "Start the application minimised to the taskbar."
        )
        self._start_minimized_cb.toggled.connect(self._on_start_minimized_changed)
        form.addRow("Start minimised:", self._start_minimized_cb)

        self._confirm_exit_cb = QCheckBox()
        self._confirm_exit_cb.setChecked(confirm_exit)
        self._confirm_exit_cb.setAccessibleName(
            "Confirm before closing with active background tasks"
        )
        self._confirm_exit_cb.setToolTip(
            "Show a confirmation dialog when closing the application "
            "while background tasks are running."
        )
        self._confirm_exit_cb.toggled.connect(self._on_confirm_exit_changed)
        form.addRow("Confirm exit with active tasks:", self._confirm_exit_cb)

        return group

    def _build_advanced_group(self, log_level: str) -> QGroupBox:
        group = QGroupBox("Advanced")
        layout = QVBoxLayout(group)
        layout.setSpacing(10)

        form = QFormLayout()
        form.setRowWrapPolicy(QFormLayout.RowWrapPolicy.DontWrapRows)
        form.setHorizontalSpacing(20)

        self._log_level_combo = QComboBox()
        for level in ("DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"):
            self._log_level_combo.addItem(level, level)
        for i in range(self._log_level_combo.count()):
            if self._log_level_combo.itemData(i) == log_level:
                self._log_level_combo.setCurrentIndex(i)
                break
        self._log_level_combo.setAccessibleName("Log verbosity level")
        self._log_level_combo.setToolTip(
            "Controls how much detail is written to the application log file. "
            "DEBUG produces very large log files; use INFO or higher in normal use."
        )
        self._log_level_combo.currentIndexChanged.connect(self._on_log_level_changed)
        form.addRow("Log level:", self._log_level_combo)
        layout.addLayout(form)

        btn_row = QHBoxLayout()
        btn_row.setSpacing(10)

        open_logs_btn = QPushButton("Open Logs Folder")
        open_logs_btn.setAccessibleName("Open application logs folder in Explorer")
        open_logs_btn.setToolTip("Open the folder containing application log files.")
        open_logs_btn.clicked.connect(self._open_logs_dir)
        open_logs_btn.setSizePolicy(
            QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed
        )
        btn_row.addWidget(open_logs_btn)

        reset_layout_btn = QPushButton("Reset UI Layout")
        reset_layout_btn.setAccessibleName(
            "Reset window geometry and sidebar state to defaults"
        )
        reset_layout_btn.setToolTip(
            "Resets the window size, position, and sidebar state to defaults. "
            "Takes effect on next launch."
        )
        reset_layout_btn.clicked.connect(self._reset_ui_layout)
        reset_layout_btn.setSizePolicy(
            QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed
        )
        btn_row.addWidget(reset_layout_btn)
        btn_row.addStretch()

        layout.addLayout(btn_row)
        return group

    def _build_about_group(self) -> QGroupBox:
        group = QGroupBox("About")
        form = QFormLayout(group)
        form.setRowWrapPolicy(QFormLayout.RowWrapPolicy.DontWrapRows)
        form.setHorizontalSpacing(20)
        form.setVerticalSpacing(6)

        form.addRow(
            "Application:",
            QLabel(__app_name__),
        )
        form.addRow("Version:", QLabel(__version__))
        form.addRow("Platform:", QLabel("Windows 10 22H2 / Windows 11 (required)"))
        return group

    # ------------------------------------------------------------------
    # Slots
    # ------------------------------------------------------------------

    def _on_theme_changed(self, _index: int) -> None:
        value = self._theme_combo.currentData()
        _log.debug("settings_theme_changed", theme=value)
        self.settings_changed.emit("theme.mode", value)

    def _on_start_minimized_changed(self, checked: bool) -> None:
        _log.debug("settings_start_minimized_changed", value=checked)
        self.settings_changed.emit("ui.start_minimized", checked)

    def _on_confirm_exit_changed(self, checked: bool) -> None:
        _log.debug("settings_confirm_exit_changed", value=checked)
        self.settings_changed.emit("ui.confirm_exit_with_active_tasks", checked)

    def _on_log_level_changed(self, _index: int) -> None:
        value = self._log_level_combo.currentData()
        _log.debug("settings_log_level_changed", level=value)
        self.settings_changed.emit("logging.level", value)

    def _open_logs_dir(self) -> None:
        import os
        import subprocess

        logs_path = self._logs_dir
        if logs_path is None:
            logs_path = Path.home() / ".windows_control_center" / "logs"

        logs_path.mkdir(parents=True, exist_ok=True)

        try:
            if os.name == "nt":
                os.startfile(str(logs_path))  # type: ignore[attr-defined]
            else:
                subprocess.Popen(["xdg-open", str(logs_path)])  # noqa: S603, S607
        except Exception as exc:  # noqa: BLE001
            _log.error("open_logs_dir_failed", path=str(logs_path), error=str(exc))

    def _reset_ui_layout(self) -> None:
        _log.info("settings_reset_ui_layout_requested")
        self.settings_changed.emit("ui._reset_layout", True)
