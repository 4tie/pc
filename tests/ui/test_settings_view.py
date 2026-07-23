"""UI tests for SettingsView."""

from __future__ import annotations

import pytest


@pytest.mark.ui
class TestSettingsView:
    def test_settings_view_creates(self, qtbot: object) -> None:
        from windows_control_center.ui.views.settings_view import SettingsView

        view = SettingsView()
        assert view is not None

    def test_theme_combo_present(self, qtbot: object) -> None:
        from PySide6.QtWidgets import QComboBox

        from windows_control_center.ui.views.settings_view import SettingsView

        view = SettingsView()
        combos = view.findChildren(QComboBox)
        accessible_names = [c.accessibleName() for c in combos]
        assert any("Theme" in name for name in accessible_names)

    def test_theme_combo_has_three_options(self, qtbot: object) -> None:
        from windows_control_center.ui.views.settings_view import SettingsView

        view = SettingsView()
        assert view._theme_combo.count() == 3  # type: ignore[attr-defined]

    def test_settings_changed_signal_on_theme_change(self, qtbot: object) -> None:
        from windows_control_center.ui.views.settings_view import SettingsView

        view = SettingsView(current_theme="light")
        changes: list[tuple[str, object]] = []
        view.settings_changed.connect(lambda k, v: changes.append((k, v)))
        view._theme_combo.setCurrentIndex(2)  # type: ignore[attr-defined]  # "Dark"
        assert any(k == "theme.mode" for k, _ in changes)

    def test_start_minimized_checkbox_reflects_config(self, qtbot: object) -> None:
        from windows_control_center.ui.views.settings_view import SettingsView

        view = SettingsView(start_minimized=True)
        assert view._start_minimized_cb.isChecked()  # type: ignore[attr-defined]

    def test_confirm_exit_checkbox_reflects_config(self, qtbot: object) -> None:
        from windows_control_center.ui.views.settings_view import SettingsView

        view = SettingsView(confirm_exit_with_active_tasks=False)
        assert not view._confirm_exit_cb.isChecked()  # type: ignore[attr-defined]

    def test_version_info_displayed(self, qtbot: object) -> None:
        from PySide6.QtWidgets import QLabel

        from windows_control_center import __version__
        from windows_control_center.ui.views.settings_view import SettingsView

        view = SettingsView()
        labels = view.findChildren(QLabel)
        texts = " ".join(lbl.text() for lbl in labels)
        assert __version__ in texts

    def test_log_level_combo_present(self, qtbot: object) -> None:
        from windows_control_center.ui.views.settings_view import SettingsView

        view = SettingsView(log_level="DEBUG")
        current_data = view._log_level_combo.currentData()  # type: ignore[attr-defined]
        assert current_data == "DEBUG"

    def test_settings_changed_signal_on_confirm_exit_change(self, qtbot: object) -> None:
        from windows_control_center.ui.views.settings_view import SettingsView

        view = SettingsView(confirm_exit_with_active_tasks=True)
        changes: list[tuple[str, object]] = []
        view.settings_changed.connect(lambda k, v: changes.append((k, v)))
        view._confirm_exit_cb.setChecked(False)  # type: ignore[attr-defined]
        assert any(k == "ui.confirm_exit_with_active_tasks" for k, _ in changes)
