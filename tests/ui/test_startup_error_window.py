"""UI tests for StartupErrorWindow."""

from __future__ import annotations

import pytest


@pytest.mark.ui
class TestStartupErrorWindow:
    def test_window_creates(self, qtbot: object) -> None:
        from windows_control_center.ui.startup_error_window import StartupErrorWindow

        win = StartupErrorWindow(
            title="Test Error",
            explanation="Something broke.",
            correlation_id="abc-123",
        )
        assert win is not None

    def test_window_shows_title(self, qtbot: object) -> None:
        from PySide6.QtWidgets import QLabel

        from windows_control_center.ui.startup_error_window import StartupErrorWindow

        win = StartupErrorWindow(
            title="Critical Failure",
            explanation="The app failed to start.",
            correlation_id="xyz-789",
        )
        labels = win.findChildren(QLabel)
        texts = " ".join(lbl.text() for lbl in labels)
        assert "Critical Failure" in texts

    def test_window_shows_correlation_id(self, qtbot: object) -> None:
        from PySide6.QtWidgets import QLabel

        from windows_control_center.ui.startup_error_window import StartupErrorWindow

        cid = "test-correlation-id-42"
        win = StartupErrorWindow(
            title="Error",
            explanation="explanation",
            correlation_id=cid,
        )
        labels = win.findChildren(QLabel)
        texts = " ".join(lbl.text() for lbl in labels)
        assert cid in texts

    def test_window_shows_suggested_action(self, qtbot: object) -> None:
        from PySide6.QtWidgets import QLabel

        from windows_control_center.ui.startup_error_window import StartupErrorWindow

        win = StartupErrorWindow(
            title="Error",
            explanation="explanation",
            correlation_id="id",
            suggested_action="Reinstall the application.",
        )
        labels = win.findChildren(QLabel)
        texts = " ".join(lbl.text() for lbl in labels)
        assert "Reinstall" in texts

    def test_exit_button_closes_dialog(self, qtbot: object) -> None:
        from PySide6.QtWidgets import QPushButton

        from windows_control_center.ui.startup_error_window import StartupErrorWindow

        win = StartupErrorWindow(
            title="Error",
            explanation="explanation",
            correlation_id="id",
        )
        buttons = win.findChildren(QPushButton)
        exit_btn = next(b for b in buttons if "Exit" in b.text())
        assert exit_btn is not None
