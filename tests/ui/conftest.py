"""Shared fixtures for UI tests.

UI tests require a running Qt application and a display.  On Replit's
Linux container neither is available, so all tests in this package are
automatically skipped unless DISPLAY or WAYLAND_DISPLAY is set.
"""

from __future__ import annotations

import os

import pytest


def pytest_collection_modifyitems(items: list[pytest.Item]) -> None:
    """Skip all tests marked 'ui' if no display is available."""
    has_display = bool(os.environ.get("DISPLAY") or os.environ.get("WAYLAND_DISPLAY"))
    if has_display:
        return

    skip_mark = pytest.mark.skip(reason="No display available — UI tests require Qt")
    for item in items:
        if item.get_closest_marker("ui"):
            item.add_marker(skip_mark)
