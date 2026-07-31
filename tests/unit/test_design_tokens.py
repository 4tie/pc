"""Unit tests for design tokens."""

from __future__ import annotations

import pytest

from windows_control_center.ui.design.tokens import (
    DARK_COLORS,
    LIGHT_COLORS,
    Animation,
    BorderRadius,
    ControlHeight,
    FontSize,
    Spacing,
    TableDensity,
    ThemeColors,
    get_colors,
    risk_color_name,
)


@pytest.mark.unit
class TestSpacing:
    def test_xs_is_smallest(self) -> None:
        assert Spacing.XS < Spacing.SM

    def test_all_positive(self) -> None:
        assert Spacing.XS > 0
        assert Spacing.SM > 0
        assert Spacing.MD > 0
        assert Spacing.LG > 0
        assert Spacing.XL > 0
        assert Spacing.XXL > 0
        assert Spacing.XXXL > 0

    def test_monotonically_increasing(self) -> None:
        assert Spacing.XS < Spacing.SM < Spacing.MD < Spacing.LG < Spacing.XL < Spacing.XXL < Spacing.XXXL


@pytest.mark.unit
class TestBorderRadius:
    def test_all_positive(self) -> None:
        assert BorderRadius.NONE == 0
        assert BorderRadius.SM > 0
        assert BorderRadius.MD > 0
        assert BorderRadius.LG > 0
        assert BorderRadius.XL > 0


@pytest.mark.unit
class TestControlHeight:
    def test_smallest_to_largest(self) -> None:
        assert ControlHeight.SM < ControlHeight.MD < ControlHeight.LG < ControlHeight.XL


@pytest.mark.unit
class TestFontSize:
    def test_caption_is_smallest(self) -> None:
        assert FontSize.CAPTION < FontSize.BODY

    def test_heading_is_larger_than_body(self) -> None:
        assert FontSize.HEADING > FontSize.BODY

    def test_title_is_largest(self) -> None:
        assert FontSize.LARGE_TITLE > FontSize.TITLE > FontSize.HEADING


@pytest.mark.unit
class TestTableDensity:
    def test_row_height_positive(self) -> None:
        assert TableDensity.ROW_HEIGHT > 0

    def test_header_height_positive(self) -> None:
        assert TableDensity.HEADER_HEIGHT > 0


@pytest.mark.unit
class TestAnimation:
    def test_durations_positive(self) -> None:
        assert Animation.SHORT_MS > 0
        assert Animation.MEDIUM_MS > 0
        assert Animation.LONG_MS > 0

    def test_short_is_shortest(self) -> None:
        assert Animation.SHORT_MS < Animation.MEDIUM_MS < Animation.LONG_MS


@pytest.mark.unit
class TestThemeColors:
    def test_light_colors_is_theme_colors(self) -> None:
        assert isinstance(LIGHT_COLORS, ThemeColors)

    def test_dark_colors_is_theme_colors(self) -> None:
        assert isinstance(DARK_COLORS, ThemeColors)

    def test_colors_are_tuples(self) -> None:
        assert isinstance(LIGHT_COLORS.accent, tuple)
        assert len(LIGHT_COLORS.accent) == 3

    def test_light_and_dark_differ(self) -> None:
        assert LIGHT_COLORS.window_bg != DARK_COLORS.window_bg

    def test_all_fields_present(self) -> None:
        fields = [
            "window_bg", "window_text", "surface", "surface_alt",
            "text_primary", "text_secondary", "accent", "accent_hover",
            "border", "success", "warning", "error", "info",
            "risk_read_only", "risk_low", "risk_moderate", "risk_high", "risk_critical",
        ]
        for f in fields:
            assert hasattr(LIGHT_COLORS, f)
            assert hasattr(DARK_COLORS, f)


@pytest.mark.unit
class TestGetColors:
    def test_light_returns_light(self) -> None:
        assert get_colors("light") is LIGHT_COLORS

    def test_dark_returns_dark(self) -> None:
        assert get_colors("dark") is DARK_COLORS

    def test_system_returns_light(self) -> None:
        assert get_colors("system") is LIGHT_COLORS

    def test_unknown_returns_light(self) -> None:
        assert get_colors("unknown") is LIGHT_COLORS


@pytest.mark.unit
class TestRiskColorName:
    def test_read_only(self) -> None:
        assert risk_color_name("read_only") == "risk_read_only"

    def test_low(self) -> None:
        assert risk_color_name("low") == "risk_low"

    def test_moderate(self) -> None:
        assert risk_color_name("moderate") == "risk_moderate"

    def test_high(self) -> None:
        assert risk_color_name("high") == "risk_high"

    def test_critical(self) -> None:
        assert risk_color_name("critical") == "risk_critical"

    def test_unknown_defaults(self) -> None:
        assert risk_color_name("unknown") == "risk_read_only"
