"""Unit tests for NavigationController."""

from __future__ import annotations

from typing import Any

import pytest

from windows_control_center.modules.registry import (
    ModuleAvailability,
    ModuleDescriptor,
    ModuleRegistry,
)
from windows_control_center.ui.navigation.controller import NavigationController


def _make_registry(*descriptors: ModuleDescriptor) -> ModuleRegistry:
    registry = ModuleRegistry()
    for d in descriptors:
        registry.register(d)
    registry.lock()
    return registry


def _make_controller(registry: ModuleRegistry) -> tuple[NavigationController, list[Any]]:
    created: list[Any] = []

    def view_factory(desc: ModuleDescriptor) -> dict[str, str]:
        obj = {"type": "real", "id": desc.module_id}
        created.append(obj)
        return obj

    def planned_factory(desc: ModuleDescriptor) -> dict[str, str]:
        obj = {"type": "planned", "id": desc.module_id}
        created.append(obj)
        return obj

    def error_factory(desc: ModuleDescriptor, cid: str) -> dict[str, str]:
        obj = {"type": "error", "id": desc.module_id, "cid": cid}
        created.append(obj)
        return obj

    ctrl = NavigationController(
        registry=registry,
        view_factory=view_factory,
        planned_view_factory=planned_factory,
        error_view_factory=error_factory,
    )
    return ctrl, created


@pytest.mark.unit
class TestNavigationControllerNavigation:
    def test_navigate_to_available_returns_real_view(self) -> None:
        reg = _make_registry(
            ModuleDescriptor("home", "Home", availability=ModuleAvailability.AVAILABLE)
        )
        ctrl, _ = _make_controller(reg)
        view = ctrl.navigate_to("home")
        assert view["type"] == "real"  # type: ignore[index]

    def test_navigate_to_planned_returns_planned_view(self) -> None:
        reg = _make_registry(
            ModuleDescriptor(
                "services",
                "Services",
                availability=ModuleAvailability.PLANNED,
                required_phase=4,
            )
        )
        ctrl, _ = _make_controller(reg)
        view = ctrl.navigate_to("services")
        assert view["type"] == "planned"  # type: ignore[index]

    def test_navigate_to_unknown_raises_key_error(self) -> None:
        reg = _make_registry(
            ModuleDescriptor("home", "Home", availability=ModuleAvailability.AVAILABLE)
        )
        ctrl, _ = _make_controller(reg)
        with pytest.raises(KeyError):
            ctrl.navigate_to("no_such_module")

    def test_navigate_updates_active_module_id(self) -> None:
        reg = _make_registry(
            ModuleDescriptor("home", "Home"),
            ModuleDescriptor("settings", "Settings"),
        )
        ctrl, _ = _make_controller(reg)
        ctrl.navigate_to("settings")
        assert ctrl.active_module_id == "settings"

    def test_view_cached_on_second_navigate(self) -> None:
        reg = _make_registry(
            ModuleDescriptor("home", "Home", availability=ModuleAvailability.AVAILABLE)
        )
        ctrl, created = _make_controller(reg)
        view1 = ctrl.navigate_to("home")
        view2 = ctrl.navigate_to("home")
        assert view1 is view2
        assert len(created) == 1

    def test_failed_view_factory_returns_error_view(self) -> None:
        reg = _make_registry(
            ModuleDescriptor("home", "Home", availability=ModuleAvailability.AVAILABLE)
        )
        error_views: list[Any] = []

        def boom(_desc: ModuleDescriptor) -> None:
            raise RuntimeError("intentional failure")

        def error_factory(desc: ModuleDescriptor, cid: str) -> dict[str, str]:
            obj = {"type": "error", "id": desc.module_id}
            error_views.append(obj)
            return obj

        ctrl = NavigationController(
            registry=reg,
            view_factory=boom,
            planned_view_factory=lambda d: {"type": "planned", "id": d.module_id},
            error_view_factory=error_factory,
        )
        view = ctrl.navigate_to("home")
        assert view["type"] == "error"  # type: ignore[index]
        assert len(error_views) == 1

    def test_failed_view_is_cached(self) -> None:
        """A failed module view must not retry the factory on every navigate."""
        reg = _make_registry(
            ModuleDescriptor("home", "Home", availability=ModuleAvailability.AVAILABLE)
        )
        calls: list[int] = []

        def boom(_desc: ModuleDescriptor) -> None:
            calls.append(1)
            raise RuntimeError("boom")

        error_views: list[Any] = []

        def error_factory(desc: ModuleDescriptor, cid: str) -> dict[str, str]:
            obj = {"type": "error"}
            error_views.append(obj)
            return obj

        ctrl = NavigationController(
            registry=reg,
            view_factory=boom,
            planned_view_factory=lambda d: {},
            error_view_factory=error_factory,
        )
        ctrl.navigate_to("home")
        ctrl.navigate_to("home")
        assert len(calls) == 1
        assert len(error_views) == 1


@pytest.mark.unit
class TestNavigationControllerListing:
    def test_all_descriptors_returns_all_modules(self) -> None:
        reg = _make_registry(
            ModuleDescriptor("home", "Home", nav_order=0),
            ModuleDescriptor("settings", "Settings", nav_order=1),
            ModuleDescriptor("services", "Services", nav_order=2,
                             availability=ModuleAvailability.PLANNED),
        )
        ctrl, _ = _make_controller(reg)
        ids = [d.module_id for d in ctrl.all_descriptors()]
        assert "home" in ids
        assert "settings" in ids
        assert "services" in ids

    def test_groups_groups_by_nav_group(self) -> None:
        reg = _make_registry(
            ModuleDescriptor("home", "Home", nav_group="main", nav_order=0),
            ModuleDescriptor("settings", "Settings", nav_group="system", nav_order=0),
        )
        ctrl, _ = _make_controller(reg)
        groups = ctrl.groups()
        assert "main" in groups
        assert "system" in groups
        assert any(d.module_id == "home" for d in groups["main"])
        assert any(d.module_id == "settings" for d in groups["system"])
