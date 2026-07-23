"""UI tests for NavigationSidebar."""

from __future__ import annotations

import pytest

from windows_control_center.modules.registry import (
    ModuleAvailability,
    ModuleDescriptor,
    ModuleRegistry,
)
from windows_control_center.ui.navigation.controller import NavigationController
from windows_control_center.ui.views.error_module_view import ErrorModuleView
from windows_control_center.ui.views.home_view import HomeView
from windows_control_center.ui.views.planned_module_view import PlannedModuleView


def _make_controller() -> NavigationController:
    reg = ModuleRegistry()
    reg.register(ModuleDescriptor("home", "Home", nav_order=0))
    reg.register(
        ModuleDescriptor(
            "services",
            "Services",
            nav_order=1,
            availability=ModuleAvailability.PLANNED,
            required_phase=4,
        )
    )
    reg.lock()
    return NavigationController(
        registry=reg,
        view_factory=lambda d: HomeView(),
        planned_view_factory=lambda d: PlannedModuleView(d),
        error_view_factory=lambda d, cid: ErrorModuleView(d, cid),
    )


@pytest.mark.ui
class TestNavigationSidebar:
    def test_sidebar_creates_without_error(self, qtbot: object) -> None:
        from windows_control_center.ui.navigation.sidebar import NavigationSidebar

        ctrl = _make_controller()
        sidebar = NavigationSidebar(ctrl)
        assert sidebar is not None

    def test_sidebar_has_buttons_for_all_modules(self, qtbot: object) -> None:
        from windows_control_center.ui.navigation.sidebar import NavigationSidebar, _NavItemButton

        ctrl = _make_controller()
        sidebar = NavigationSidebar(ctrl)
        buttons = sidebar.findChildren(_NavItemButton)
        module_ids = {btn.module_id for btn in buttons}
        assert "home" in module_ids
        assert "services" in module_ids

    def test_collapsed_sidebar_is_narrower(self, qtbot: object) -> None:
        from windows_control_center.ui.navigation.sidebar import (
            NavigationSidebar,
        )

        ctrl = _make_controller()
        sidebar_exp = NavigationSidebar(ctrl, collapsed=False)
        sidebar_col = NavigationSidebar(ctrl, collapsed=True)
        assert sidebar_exp.width() > sidebar_col.width()

    def test_toggle_collapse_changes_width(self, qtbot: object) -> None:
        from windows_control_center.ui.navigation.sidebar import NavigationSidebar

        ctrl = _make_controller()
        sidebar = NavigationSidebar(ctrl, collapsed=False)
        expanded_width = sidebar.width()
        sidebar.set_collapsed(True)
        assert sidebar.width() < expanded_width

    def test_select_module_marks_button_checked(self, qtbot: object) -> None:
        from windows_control_center.ui.navigation.sidebar import NavigationSidebar, _NavItemButton

        ctrl = _make_controller()
        sidebar = NavigationSidebar(ctrl)
        sidebar.select_module("services")
        buttons = sidebar.findChildren(_NavItemButton)
        services_btn = next(b for b in buttons if b.module_id == "services")
        assert services_btn.isChecked()

    def test_module_selected_signal_emitted(self, qtbot: object) -> None:
        from windows_control_center.ui.navigation.sidebar import NavigationSidebar, _NavItemButton

        ctrl = _make_controller()
        sidebar = NavigationSidebar(ctrl)
        selected: list[str] = []
        sidebar.module_selected.connect(selected.append)

        buttons = sidebar.findChildren(_NavItemButton)
        home_btn = next(b for b in buttons if b.module_id == "home")
        home_btn.click()
        assert "home" in selected

    def test_collapsed_mode_shows_tooltips(self, qtbot: object) -> None:
        from windows_control_center.ui.navigation.sidebar import NavigationSidebar, _NavItemButton

        ctrl = _make_controller()
        sidebar = NavigationSidebar(ctrl, collapsed=True)
        buttons = sidebar.findChildren(_NavItemButton)
        for btn in buttons:
            assert btn.toolTip() != ""


@pytest.mark.ui
class TestNavigationControllerIntegration:
    def test_navigate_to_planned_returns_planned_view(self, qtbot: object) -> None:
        ctrl = _make_controller()
        view = ctrl.navigate_to("services")
        assert isinstance(view, PlannedModuleView)

    def test_planned_view_contains_module_name(self, qtbot: object) -> None:
        from PySide6.QtWidgets import QLabel

        ctrl = _make_controller()
        view = ctrl.navigate_to("services")
        labels = view.findChildren(QLabel)
        texts = [lbl.text() for lbl in labels]
        assert any("Services" in t for t in texts)

    def test_planned_view_contains_no_action_buttons(self, qtbot: object) -> None:
        from PySide6.QtWidgets import QPushButton

        ctrl = _make_controller()
        view = ctrl.navigate_to("services")
        buttons = view.findChildren(QPushButton)
        assert len(buttons) == 0
