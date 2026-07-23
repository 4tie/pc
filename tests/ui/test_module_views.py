"""UI tests for module views."""

from __future__ import annotations

import pytest

from windows_control_center.modules.registry import ModuleAvailability, ModuleDescriptor


@pytest.mark.ui
class TestPlannedModuleView:
    def test_view_creates(self, qtbot: object) -> None:
        from windows_control_center.ui.views.planned_module_view import PlannedModuleView

        desc = ModuleDescriptor(
            "services",
            "Services",
            availability=ModuleAvailability.PLANNED,
            required_phase=4,
            unavailability_reason="Scheduled for Phase 4.",
        )
        view = PlannedModuleView(desc)
        assert view is not None

    def test_view_shows_module_name(self, qtbot: object) -> None:
        from PySide6.QtWidgets import QLabel

        from windows_control_center.ui.views.planned_module_view import PlannedModuleView

        desc = ModuleDescriptor("network", "Network", availability=ModuleAvailability.PLANNED)
        view = PlannedModuleView(desc)
        labels = view.findChildren(QLabel)
        texts = " ".join(lbl.text() for lbl in labels)
        assert "Network" in texts

    def test_view_shows_scheduled_message(self, qtbot: object) -> None:
        from PySide6.QtWidgets import QLabel

        from windows_control_center.ui.views.planned_module_view import PlannedModuleView

        desc = ModuleDescriptor("cleanup", "Cleanup", availability=ModuleAvailability.PLANNED)
        view = PlannedModuleView(desc)
        labels = view.findChildren(QLabel)
        texts = " ".join(lbl.text() for lbl in labels)
        assert "Scheduled" in texts or "later implementation" in texts

    def test_view_shows_required_phase(self, qtbot: object) -> None:
        from PySide6.QtWidgets import QLabel

        from windows_control_center.ui.views.planned_module_view import PlannedModuleView

        desc = ModuleDescriptor(
            "drivers",
            "Drivers",
            availability=ModuleAvailability.PLANNED,
            required_phase=5,
        )
        view = PlannedModuleView(desc)
        labels = view.findChildren(QLabel)
        texts = " ".join(lbl.text() for lbl in labels)
        assert "5" in texts

    def test_view_has_no_action_buttons(self, qtbot: object) -> None:
        from PySide6.QtWidgets import QPushButton

        from windows_control_center.ui.views.planned_module_view import PlannedModuleView

        desc = ModuleDescriptor("backup", "Backup", availability=ModuleAvailability.PLANNED)
        view = PlannedModuleView(desc)
        buttons = view.findChildren(QPushButton)
        assert len(buttons) == 0


@pytest.mark.ui
class TestErrorModuleView:
    def test_view_creates(self, qtbot: object) -> None:
        from windows_control_center.ui.views.error_module_view import ErrorModuleView

        desc = ModuleDescriptor("home", "Home")
        view = ErrorModuleView(desc, correlation_id="err-cid-001")
        assert view is not None

    def test_view_shows_module_name(self, qtbot: object) -> None:
        from PySide6.QtWidgets import QLabel

        from windows_control_center.ui.views.error_module_view import ErrorModuleView

        desc = ModuleDescriptor("home", "Home")
        view = ErrorModuleView(desc, correlation_id="err-cid-001")
        labels = view.findChildren(QLabel)
        texts = " ".join(lbl.text() for lbl in labels)
        assert "Home" in texts

    def test_view_shows_correlation_id(self, qtbot: object) -> None:
        from PySide6.QtWidgets import QLabel

        from windows_control_center.ui.views.error_module_view import ErrorModuleView

        cid = "err-cid-unique-42"
        desc = ModuleDescriptor("home", "Home")
        view = ErrorModuleView(desc, correlation_id=cid)
        labels = view.findChildren(QLabel)
        texts = " ".join(lbl.text() for lbl in labels)
        assert cid in texts

    def test_view_has_copy_button(self, qtbot: object) -> None:
        from PySide6.QtWidgets import QPushButton

        from windows_control_center.ui.views.error_module_view import ErrorModuleView

        desc = ModuleDescriptor("home", "Home")
        view = ErrorModuleView(desc, correlation_id="id")
        buttons = view.findChildren(QPushButton)
        assert any("Copy" in b.text() for b in buttons)


@pytest.mark.ui
class TestHomeView:
    def test_home_view_creates(self, qtbot: object) -> None:
        from windows_control_center.ui.views.home_view import HomeView

        view = HomeView()
        assert view is not None

    def test_home_view_shows_app_name(self, qtbot: object) -> None:
        from PySide6.QtWidgets import QLabel

        from windows_control_center import __app_name__
        from windows_control_center.ui.views.home_view import HomeView

        view = HomeView()
        labels = view.findChildren(QLabel)
        texts = " ".join(lbl.text() for lbl in labels)
        assert __app_name__ in texts

    def test_home_view_shows_version(self, qtbot: object) -> None:
        from PySide6.QtWidgets import QLabel

        from windows_control_center import __version__
        from windows_control_center.ui.views.home_view import HomeView

        view = HomeView()
        labels = view.findChildren(QLabel)
        texts = " ".join(lbl.text() for lbl in labels)
        assert __version__ in texts
