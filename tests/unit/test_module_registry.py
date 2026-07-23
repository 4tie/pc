"""Unit tests for the module registry."""

from __future__ import annotations

import pytest

from windows_control_center.modules.registry import (
    ModuleAvailability,
    ModuleDescriptor,
    ModuleRegistry,
)


def _make_descriptor(
    module_id: str = "test_module",
    display_name: str = "Test Module",
    availability: ModuleAvailability = ModuleAvailability.AVAILABLE,
    nav_order: int = 0,
) -> ModuleDescriptor:
    return ModuleDescriptor(
        module_id=module_id,
        display_name=display_name,
        availability=availability,
        nav_order=nav_order,
    )


@pytest.mark.unit
class TestModuleRegistry:
    def test_register_and_retrieve(self) -> None:
        registry = ModuleRegistry()
        desc = _make_descriptor("home", "Home")
        registry.register(desc)
        assert registry.get("home") is desc

    def test_raises_on_duplicate_registration(self) -> None:
        registry = ModuleRegistry()
        registry.register(_make_descriptor("home"))
        with pytest.raises(KeyError, match="home"):
            registry.register(_make_descriptor("home"))

    def test_raises_on_unknown_module_id(self) -> None:
        registry = ModuleRegistry()
        with pytest.raises(KeyError):
            registry.get("nonexistent")

    def test_is_registered_returns_true_for_known(self) -> None:
        registry = ModuleRegistry()
        registry.register(_make_descriptor("home"))
        assert registry.is_registered("home") is True

    def test_is_registered_returns_false_for_unknown(self) -> None:
        registry = ModuleRegistry()
        assert registry.is_registered("ghost") is False

    def test_count_reflects_registrations(self) -> None:
        registry = ModuleRegistry()
        assert registry.count() == 0
        registry.register(_make_descriptor("a"))
        registry.register(_make_descriptor("b"))
        assert registry.count() == 2

    def test_list_all_returns_all_modules(self) -> None:
        registry = ModuleRegistry()
        registry.register(_make_descriptor("a", nav_order=2))
        registry.register(_make_descriptor("b", nav_order=1))
        modules = registry.list_all()
        assert len(modules) == 2

    def test_list_all_is_sorted_by_nav_order(self) -> None:
        registry = ModuleRegistry()
        registry.register(_make_descriptor("z", "Z", nav_order=10))
        registry.register(_make_descriptor("a", "A", nav_order=1))
        registry.register(_make_descriptor("m", "M", nav_order=5))
        ids = [m.module_id for m in registry.list_all()]
        assert ids == ["a", "m", "z"]

    def test_list_available_filters_planned(self) -> None:
        registry = ModuleRegistry()
        registry.register(_make_descriptor("live", availability=ModuleAvailability.AVAILABLE))
        registry.register(_make_descriptor("future", availability=ModuleAvailability.PLANNED))
        available = registry.list_available()
        assert len(available) == 1
        assert available[0].module_id == "live"

    def test_lock_prevents_further_registration(self) -> None:
        registry = ModuleRegistry()
        registry.register(_make_descriptor("a"))
        registry.lock()
        with pytest.raises(RuntimeError):
            registry.register(_make_descriptor("b"))

    def test_lock_does_not_affect_reads(self) -> None:
        registry = ModuleRegistry()
        registry.register(_make_descriptor("a"))
        registry.lock()
        assert registry.get("a").module_id == "a"
        assert registry.count() == 1


@pytest.mark.unit
class TestModuleDescriptor:
    def test_default_availability_is_available(self) -> None:
        desc = ModuleDescriptor(module_id="x", display_name="X")
        assert desc.availability == ModuleAvailability.AVAILABLE

    def test_default_nav_group_is_main(self) -> None:
        desc = ModuleDescriptor(module_id="x", display_name="X")
        assert desc.nav_group == "main"

    def test_planned_module_has_required_phase(self) -> None:
        desc = ModuleDescriptor(
            module_id="future",
            display_name="Future",
            availability=ModuleAvailability.PLANNED,
            required_phase=3,
        )
        assert desc.required_phase == 3
