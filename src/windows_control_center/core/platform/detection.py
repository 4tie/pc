"""Windows platform detection utilities.

Provides a clean interface for detecting whether the application is running on
a supported Windows platform. UI and service layers should call these functions
rather than checking sys.platform directly.
"""

from __future__ import annotations

import platform
import sys
from dataclasses import dataclass

from windows_control_center.core.errors.base import UnsupportedPlatformError


@dataclass(frozen=True)
class WindowsVersionInfo:
    """Immutable snapshot of the detected Windows version."""

    major: int
    minor: int
    build: int
    release: str
    version_string: str


def is_windows() -> bool:
    """Return True if the current operating system is Windows."""
    return sys.platform == "win32"


def get_windows_version() -> WindowsVersionInfo | None:
    """Return detailed Windows version information.

    Returns None when not running on Windows. Callers must handle None
    rather than assuming the platform; do not substitute fake version data.
    """
    if not is_windows():
        return None

    # sys.getwindowsversion() is only available on Windows.
    win_ver = sys.getwindowsversion()  # type: ignore[attr-defined]

    return WindowsVersionInfo(
        major=win_ver.major,
        minor=win_ver.minor,
        build=win_ver.build,
        release=platform.release(),
        version_string=platform.version(),
    )


def get_platform_name() -> str:
    """Return a human-readable platform identifier suitable for error messages."""
    system = platform.system() or "Unknown"
    release = platform.release() or ""
    machine = platform.machine() or ""
    return f"{system} {release} ({machine})".strip()


def require_windows() -> None:
    """Assert that the application is running on Windows.

    On Windows this function returns normally.
    On any other platform it raises UnsupportedPlatformError.

    Call this during application startup to enforce the platform requirement
    before initializing Windows-specific infrastructure.
    """
    if not is_windows():
        raise UnsupportedPlatformError(platform_name=get_platform_name())
