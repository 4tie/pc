"""Unit tests for theme helper functions."""

from __future__ import annotations

import pytest

from windows_control_center.ui.theme import color_for_risk, color_for_status, get_theme_colors


@pytest.mark.unit
class TestGetThemeColors:
    def test_returns_theme_colors(self) -> None:
        result = get_theme_colors("light")
        assert hasattr(result, "window_bg")

    def test_dark_returns_dark(self) -> None:
        from windows_control_center.ui.design.tokens import DARK_COLORS

        result = get_theme_colors("dark")
        assert result is DARK_COLORS

    def test_system_returns_light(self) -> None:
        from windows_control_center.ui.design.tokens import LIGHT_COLORS

        result = get_theme_colors("system")
        assert result is LIGHT_COLORS


@pytest.mark.unit
class TestColorForRisk:
    def test_read_only(self) -> None:
        r, g, b = color_for_risk("read_only")
        assert isinstance(r, int)
        assert isinstance(g, int)
        assert isinstance(b, int)

    def test_low(self) -> None:
        r, g, b = color_for_risk("low")
        assert isinstance(r, int)

    def test_moderate(self) -> None:
        r, g, b = color_for_risk("moderate")
        assert isinstance(r, int)

    def test_high(self) -> None:
        r, g, b = color_for_risk("high")
        assert isinstance(r, int)

    def test_critical(self) -> None:
        r, g, b = color_for_risk("critical")
        assert isinstance(r, int)

    def test_unknown_returns_read_only(self) -> None:
        assert color_for_risk("unknown") == color_for_risk("read_only")

    def test_different_levels_differ(self) -> None:
        low = color_for_risk("low")
        high = color_for_risk("high")
        assert low != high


@pytest.mark.unit
class TestColorForStatus:
    def test_success(self) -> None:
        r, g, b = color_for_status("success")
        assert isinstance(r, int)

    def test_warning(self) -> None:
        r, g, b = color_for_status("warning")
        assert isinstance(r, int)

    def test_error(self) -> None:
        r, g, b = color_for_status("error")
        assert isinstance(r, int)

    def test_info(self) -> None:
        r, g, b = color_for_status("info")
        assert isinstance(r, int)

    def test_unknown_defaults_to_info(self) -> None:
        assert color_for_status("unknown") == color_for_status("info")
