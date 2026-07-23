"""Unit tests for AppState."""

from __future__ import annotations

import pytest

from windows_control_center.app.state import AppHealth, AppState, ModuleHealth


@pytest.mark.unit
class TestAppStateDefaults:
    def test_default_active_module(self) -> None:
        state = AppState()
        assert state.active_module_id == "home"

    def test_default_sidebar_not_collapsed(self) -> None:
        state = AppState()
        assert state.sidebar_collapsed is False

    def test_default_theme(self) -> None:
        state = AppState()
        assert state.current_theme == "system"

    def test_default_not_elevated(self) -> None:
        state = AppState()
        assert state.is_elevated is False

    def test_default_advanced_mode_off(self) -> None:
        state = AppState()
        assert state.advanced_mode is False

    def test_default_window_geometry_none(self) -> None:
        state = AppState()
        assert state.window_geometry is None

    def test_default_window_state_none(self) -> None:
        state = AppState()
        assert state.window_state is None

    def test_default_health_healthy(self) -> None:
        state = AppState()
        assert state.health == AppHealth.HEALTHY

    def test_default_last_clean_shutdown_true(self) -> None:
        state = AppState()
        assert state.last_clean_shutdown is True


@pytest.mark.unit
class TestAppStateSetters:
    def test_set_active_module_id(self) -> None:
        state = AppState()
        state.active_module_id = "services"
        assert state.active_module_id == "services"

    def test_set_sidebar_collapsed(self) -> None:
        state = AppState()
        state.sidebar_collapsed = True
        assert state.sidebar_collapsed is True

    def test_set_theme_dark(self) -> None:
        state = AppState()
        state.current_theme = "dark"
        assert state.current_theme == "dark"

    def test_set_is_elevated(self) -> None:
        state = AppState()
        state.is_elevated = True
        assert state.is_elevated is True

    def test_set_advanced_mode(self) -> None:
        state = AppState()
        state.advanced_mode = True
        assert state.advanced_mode is True

    def test_set_window_geometry(self) -> None:
        state = AppState()
        data = b"\x00\x01\x02\x03"
        state.window_geometry = data
        assert state.window_geometry == data

    def test_set_window_state(self) -> None:
        state = AppState()
        data = b"\x04\x05\x06"
        state.window_state = data
        assert state.window_state == data

    def test_set_health_degraded(self) -> None:
        state = AppState()
        state.health = AppHealth.DEGRADED
        assert state.health == AppHealth.DEGRADED

    def test_set_last_clean_shutdown_false(self) -> None:
        state = AppState()
        state.last_clean_shutdown = False
        assert state.last_clean_shutdown is False


@pytest.mark.unit
class TestAppStateListeners:
    def test_listener_called_on_active_module_change(self) -> None:
        state = AppState()
        calls: list[int] = []
        state.add_listener(lambda: calls.append(1))
        state.active_module_id = "network"
        assert len(calls) == 1

    def test_listener_called_on_sidebar_change(self) -> None:
        state = AppState()
        calls: list[int] = []
        state.add_listener(lambda: calls.append(1))
        state.sidebar_collapsed = True
        assert len(calls) == 1

    def test_listener_called_on_health_change(self) -> None:
        state = AppState()
        calls: list[int] = []
        state.add_listener(lambda: calls.append(1))
        state.health = AppHealth.UNHEALTHY
        assert len(calls) == 1

    def test_multiple_listeners(self) -> None:
        state = AppState()
        a: list[int] = []
        b: list[int] = []
        state.add_listener(lambda: a.append(1))
        state.add_listener(lambda: b.append(1))
        state.active_module_id = "cleanup"
        assert len(a) == 1
        assert len(b) == 1

    def test_remove_listener(self) -> None:
        state = AppState()
        calls: list[int] = []

        def cb() -> None:
            calls.append(1)

        state.add_listener(cb)
        state.remove_listener(cb)
        state.active_module_id = "backup"
        assert calls == []

    def test_remove_listener_not_registered_is_noop(self) -> None:
        state = AppState()
        state.remove_listener(lambda: None)  # should not raise

    def test_geometry_change_does_not_fire_listeners(self) -> None:
        """Window geometry changes are frequent; they should not trigger listeners."""
        state = AppState()
        calls: list[int] = []
        state.add_listener(lambda: calls.append(1))
        state.window_geometry = b"\x00"
        state.window_state = b"\x01"
        assert calls == []


@pytest.mark.unit
class TestModuleHealth:
    def test_set_and_get_module_health(self) -> None:
        state = AppState()
        record = ModuleHealth(module_id="services", healthy=False, error_message="crash")
        state.set_module_health(record)
        result = state.get_module_health("services")
        assert result is not None
        assert result.module_id == "services"
        assert result.healthy is False
        assert result.error_message == "crash"

    def test_get_unknown_module_health_returns_none(self) -> None:
        state = AppState()
        assert state.get_module_health("unknown") is None

    def test_all_module_health_returns_list(self) -> None:
        state = AppState()
        state.set_module_health(ModuleHealth("a", True))
        state.set_module_health(ModuleHealth("b", False))
        result = state.all_module_health()
        assert len(result) == 2

    def test_set_module_health_notifies_listeners(self) -> None:
        state = AppState()
        calls: list[int] = []
        state.add_listener(lambda: calls.append(1))
        state.set_module_health(ModuleHealth("x", True))
        assert len(calls) == 1
