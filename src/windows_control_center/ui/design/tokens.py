"""Centralized design tokens for Windows Control Center.

All spacing, typography, sizing, and color values used across the UI
are defined here.  Modules must import tokens rather than hardcoding
magic numbers.

Tokens are plain Python constants — no Qt dependency at this level
so they remain testable without a display.
"""

from __future__ import annotations

from dataclasses import dataclass

# ---------------------------------------------------------------------------
# Spacing
# ---------------------------------------------------------------------------

class Spacing:
    """Spacing scale in pixels."""

    XS: int = 4
    SM: int = 8
    MD: int = 12
    LG: int = 16
    XL: int = 24
    XXL: int = 32
    XXXL: int = 48


# ---------------------------------------------------------------------------
# Border radius
# ---------------------------------------------------------------------------

class BorderRadius:
    """Border radius scale in pixels."""

    NONE: int = 0
    SM: int = 3
    MD: int = 4
    LG: int = 6
    XL: int = 8


# ---------------------------------------------------------------------------
# Control heights
# ---------------------------------------------------------------------------

class ControlHeight:
    """Standard control heights in pixels."""

    SM: int = 24
    MD: int = 28
    LG: int = 32
    XL: int = 36


# ---------------------------------------------------------------------------
# Typography
# ---------------------------------------------------------------------------

class FontSize:
    """Font size scale in points."""

    CAPTION: int = 9
    BODY_SMALL: int = 10
    BODY: int = 11
    BODY_BOLD: int = 11
    SUBHEADING: int = 13
    HEADING: int = 16
    TITLE: int = 20
    LARGE_TITLE: int = 26


# ---------------------------------------------------------------------------
# Table density
# ---------------------------------------------------------------------------

class TableDensity:
    """Table row and header height in pixels."""

    ROW_HEIGHT: int = 28
    HEADER_HEIGHT: int = 32
    MIN_COLUMN_WIDTH: int = 60
    MAX_COLUMN_WIDTH: int = 400


# ---------------------------------------------------------------------------
# Animation
# ---------------------------------------------------------------------------

class Animation:
    """Animation durations in milliseconds."""

    SHORT_MS: int = 100
    MEDIUM_MS: int = 200
    LONG_MS: int = 350


# ---------------------------------------------------------------------------
# Semantic colors (shared between light and dark)
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class ThemeColors:
    """Complete color palette for a single theme mode.

    Each field is a ``(r, g, b)`` tuple suitable for constructing
    ``QColor(r, g, b)``.
    """

    # Window chrome
    window_bg: tuple[int, int, int]
    window_text: tuple[int, int, int]

    # Base surfaces
    surface: tuple[int, int, int]
    surface_alt: tuple[int, int, int]
    surface_hover: tuple[int, int, int]
    surface_selected: tuple[int, int, int]

    # Text
    text_primary: tuple[int, int, int]
    text_secondary: tuple[int, int, int]
    text_disabled: tuple[int, int, int]
    text_on_accent: tuple[int, int, int]

    # Accent
    accent: tuple[int, int, int]
    accent_hover: tuple[int, int, int]

    # Borders
    border: tuple[int, int, int]
    border_subtle: tuple[int, int, int]

    # Semantic status
    success: tuple[int, int, int]
    warning: tuple[int, int, int]
    error: tuple[int, int, int]
    info: tuple[int, int, int]

    # Risk levels
    risk_read_only: tuple[int, int, int]
    risk_low: tuple[int, int, int]
    risk_moderate: tuple[int, int, int]
    risk_high: tuple[int, int, int]
    risk_critical: tuple[int, int, int]

    # Tooltips
    tooltip_bg: tuple[int, int, int]
    tooltip_text: tuple[int, int, int]

    # Sidebar
    sidebar_bg: tuple[int, int, int]
    sidebar_text: tuple[int, int, int]
    sidebar_selected_bg: tuple[int, int, int]
    sidebar_selected_text: tuple[int, int, int]
    sidebar_hover_bg: tuple[int, int, int]

    # Status bar
    status_bar_bg: tuple[int, int, int]
    status_bar_text: tuple[int, int, int]

    # Card
    card_bg: tuple[int, int, int]
    card_border: tuple[int, int, int]

    # Input
    input_bg: tuple[int, int, int]
    input_border: tuple[int, int, int]
    input_focus_border: tuple[int, int, int]

    # Scrollbar
    scrollbar_bg: tuple[int, int, int]
    scrollbar_handle: tuple[int, int, int]


# ---------------------------------------------------------------------------
# Light theme
# ---------------------------------------------------------------------------

LIGHT_COLORS = ThemeColors(
    window_bg=(245, 245, 245),
    window_text=(30, 30, 30),
    surface=(255, 255, 255),
    surface_alt=(243, 243, 243),
    surface_hover=(235, 235, 235),
    surface_selected=(220, 232, 245),
    text_primary=(30, 30, 30),
    text_secondary=(96, 96, 96),
    text_disabled=(170, 170, 170),
    text_on_accent=(255, 255, 255),
    accent=(0, 120, 212),
    accent_hover=(0, 100, 190),
    border=(210, 210, 210),
    border_subtle=(230, 230, 230),
    success=(16, 124, 16),
    warning=(202, 135, 0),
    error=(196, 43, 28),
    info=(0, 120, 212),
    risk_read_only=(120, 120, 120),
    risk_low=(16, 124, 16),
    risk_moderate=(202, 135, 0),
    risk_high=(209, 80, 0),
    risk_critical=(196, 43, 28),
    tooltip_bg=(255, 255, 220),
    tooltip_text=(30, 30, 30),
    sidebar_bg=(240, 240, 240),
    sidebar_text=(50, 50, 50),
    sidebar_selected_bg=(220, 232, 245),
    sidebar_selected_text=(0, 100, 180),
    sidebar_hover_bg=(230, 230, 230),
    status_bar_bg=(240, 240, 240),
    status_bar_text=(80, 80, 80),
    card_bg=(255, 255, 255),
    card_border=(210, 210, 210),
    input_bg=(255, 255, 255),
    input_border=(180, 180, 180),
    input_focus_border=(0, 120, 212),
    scrollbar_bg=(240, 240, 240),
    scrollbar_handle=(180, 180, 180),
)


# ---------------------------------------------------------------------------
# Dark theme
# ---------------------------------------------------------------------------

DARK_COLORS = ThemeColors(
    window_bg=(32, 32, 32),
    window_text=(220, 220, 220),
    surface=(37, 37, 37),
    surface_alt=(45, 45, 45),
    surface_hover=(55, 55, 55),
    surface_selected=(50, 70, 100),
    text_primary=(220, 220, 220),
    text_secondary=(153, 153, 153),
    text_disabled=(90, 90, 90),
    text_on_accent=(255, 255, 255),
    accent=(76, 163, 228),
    accent_hover=(96, 178, 240),
    border=(60, 60, 60),
    border_subtle=(50, 50, 50),
    success=(80, 180, 80),
    warning=(220, 170, 40),
    error=(220, 80, 70),
    info=(76, 163, 228),
    risk_read_only=(120, 120, 120),
    risk_low=(80, 180, 80),
    risk_moderate=(220, 170, 40),
    risk_high=(220, 130, 40),
    risk_critical=(220, 80, 70),
    tooltip_bg=(53, 53, 53),
    tooltip_text=(220, 220, 220),
    sidebar_bg=(28, 28, 28),
    sidebar_text=(180, 180, 180),
    sidebar_selected_bg=(50, 70, 100),
    sidebar_selected_text=(120, 185, 240),
    sidebar_hover_bg=(45, 45, 45),
    status_bar_bg=(28, 28, 28),
    status_bar_text=(150, 150, 150),
    card_bg=(37, 37, 37),
    card_border=(60, 60, 60),
    input_bg=(45, 45, 45),
    input_border=(80, 80, 80),
    input_focus_border=(76, 163, 228),
    scrollbar_bg=(37, 37, 37),
    scrollbar_handle=(70, 70, 70),
)


# ---------------------------------------------------------------------------
# Helper
# ---------------------------------------------------------------------------

def get_colors(mode: str) -> ThemeColors:
    """Return the color palette for the given theme mode.

    Args:
        mode: One of ``"light"``, ``"dark"``, or ``"system"``.

    Returns:
        The matching ``ThemeColors``.  ``"system"`` currently falls back
        to the light palette; the caller should query the OS if needed.
    """
    if mode == "dark":
        return DARK_COLORS
    return LIGHT_COLORS


def risk_color_name(level: str) -> str:
    """Return the ThemeColors field name for a given risk level string."""
    mapping = {
        "read_only": "risk_read_only",
        "low": "risk_low",
        "moderate": "risk_moderate",
        "high": "risk_high",
        "critical": "risk_critical",
    }
    return mapping.get(level, "risk_read_only")
