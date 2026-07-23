"""Unit tests for platform detection utilities.

These tests run on all platforms. On Linux/macOS (the CI and Replit
environment), is_windows() must return False and require_windows() must
raise UnsupportedPlatformError.
"""

from __future__ import annotations

import sys

import pytest

from windows_control_center.core.errors.base import UnsupportedPlatformError
from windows_control_center.core.platform.detection import (
    get_platform_name,
    get_windows_version,
    is_windows,
    require_windows,
)


@pytest.mark.unit
class TestIsWindows:
    def test_returns_bool(self) -> None:
        result = is_windows()
        assert isinstance(result, bool)

    def test_matches_sys_platform(self) -> None:
        expected = sys.platform == "win32"
        assert is_windows() == expected

    def test_false_on_linux(self) -> None:
        if sys.platform != "win32":
            assert is_windows() is False

    def test_true_on_windows(self) -> None:
        if sys.platform == "win32":
            assert is_windows() is True


@pytest.mark.unit
class TestGetWindowsVersion:
    def test_returns_none_on_non_windows(self) -> None:
        if sys.platform != "win32":
            assert get_windows_version() is None

    def test_returns_version_info_on_windows(self) -> None:
        if sys.platform == "win32":
            info = get_windows_version()
            assert info is not None
            assert info.major >= 10
            assert info.build > 0

    def test_version_info_is_immutable(self) -> None:
        if sys.platform == "win32":
            import dataclasses
            info = get_windows_version()
            assert info is not None
            with pytest.raises(dataclasses.FrozenInstanceError):
                info.major = 99  # type: ignore[misc]


@pytest.mark.unit
class TestGetPlatformName:
    def test_returns_non_empty_string(self) -> None:
        name = get_platform_name()
        assert isinstance(name, str)
        assert len(name) > 0

    def test_does_not_raise(self) -> None:
        get_platform_name()  # should never raise


@pytest.mark.unit
class TestRequireWindows:
    def test_raises_on_non_windows(self) -> None:
        if sys.platform != "win32":
            with pytest.raises(UnsupportedPlatformError) as exc_info:
                require_windows()
            error = exc_info.value
            assert error.platform_name
            assert error.title == "Unsupported Platform"
            assert error.explanation
            assert error.suggested_action
            assert error.correlation_id

    def test_passes_on_windows(self) -> None:
        if sys.platform == "win32":
            require_windows()  # must not raise

    def test_error_contains_platform_name(self) -> None:
        if sys.platform != "win32":
            with pytest.raises(UnsupportedPlatformError) as exc_info:
                require_windows()
            assert get_platform_name() in exc_info.value.explanation
