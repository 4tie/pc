"""Mutable application runtime state.

``AppState`` holds the runtime state that changes during normal operation.
It is distinct from ``AppConfig`` (frozen, persisted user preferences) and
``UiStateManager`` (window geometry persistence).

``AppState`` is registered in the ``DependencyContainer`` during bootstrap
and is the single authoritative source of truth for runtime state.

Thread safety: all attribute access serialises through an internal lock.
Registered listeners are invoked on the calling thread after each change.
"""

from __future__ import annotations

import contextlib
import threading
from collections.abc import Callable
from dataclasses import dataclass
from enum import Enum, auto
from typing import Literal


class AppHealth(Enum):
    """Overall application health status."""

    HEALTHY = auto()
    """All subsystems are operating normally."""

    DEGRADED = auto()
    """One or more non-critical subsystems have failed."""

    UNHEALTHY = auto()
    """A critical subsystem has failed; user action may be required."""


@dataclass
class ModuleHealth:
    """Health record for a single feature module."""

    module_id: str
    healthy: bool
    error_message: str = ""


class AppState:
    """Mutable runtime state for the application.

    Provides typed properties for each state field. Mutating any property
    triggers all registered listeners so that UI components can react without
    polling.

    Example::

        state = AppState()
        state.add_listener(on_state_changed)
        state.active_module_id = "services"  # listener is called
    """

    def __init__(self) -> None:
        self._lock = threading.Lock()

        # Navigation
        self._active_module_id: str = "home"
        self._sidebar_collapsed: bool = False

        # Appearance
        self._current_theme: Literal["system", "light", "dark"] = "system"

        # Security / elevation
        self._is_elevated: bool = False
        self._advanced_mode: bool = False

        # Window geometry (serialised Qt byte arrays stored as bytes)
        self._window_geometry: bytes | None = None
        self._window_state: bytes | None = None

        # Health
        self._health: AppHealth = AppHealth.HEALTHY
        self._module_health: dict[str, ModuleHealth] = {}

        # Lifecycle
        self._last_clean_shutdown: bool = True

        # Change listeners
        self._listeners: list[Callable[[], None]] = []

    # ------------------------------------------------------------------
    # Listener management
    # ------------------------------------------------------------------

    def add_listener(self, callback: Callable[[], None]) -> None:
        """Register a callback invoked after any state change."""
        with self._lock:
            self._listeners.append(callback)

    def remove_listener(self, callback: Callable[[], None]) -> None:
        """Remove a previously registered listener. No-op if not found."""
        with self._lock, contextlib.suppress(ValueError):
            self._listeners.remove(callback)

    def _notify(self) -> None:
        """Invoke all registered listeners without holding the lock."""
        with self._lock:
            listeners = list(self._listeners)
        for cb in listeners:
            cb()

    # ------------------------------------------------------------------
    # active_module_id
    # ------------------------------------------------------------------

    @property
    def active_module_id(self) -> str:
        """Identifier of the currently visible module."""
        with self._lock:
            return self._active_module_id

    @active_module_id.setter
    def active_module_id(self, value: str) -> None:
        with self._lock:
            self._active_module_id = value
        self._notify()

    # ------------------------------------------------------------------
    # sidebar_collapsed
    # ------------------------------------------------------------------

    @property
    def sidebar_collapsed(self) -> bool:
        """Whether the navigation sidebar is collapsed to icon-only mode."""
        with self._lock:
            return self._sidebar_collapsed

    @sidebar_collapsed.setter
    def sidebar_collapsed(self, value: bool) -> None:
        with self._lock:
            self._sidebar_collapsed = value
        self._notify()

    # ------------------------------------------------------------------
    # current_theme
    # ------------------------------------------------------------------

    @property
    def current_theme(self) -> Literal["system", "light", "dark"]:
        """Active theme mode."""
        with self._lock:
            return self._current_theme

    @current_theme.setter
    def current_theme(self, value: Literal["system", "light", "dark"]) -> None:
        with self._lock:
            self._current_theme = value
        self._notify()

    # ------------------------------------------------------------------
    # is_elevated
    # ------------------------------------------------------------------

    @property
    def is_elevated(self) -> bool:
        """Whether the process is running with administrator privileges."""
        with self._lock:
            return self._is_elevated

    @is_elevated.setter
    def is_elevated(self, value: bool) -> None:
        with self._lock:
            self._is_elevated = value
        self._notify()

    # ------------------------------------------------------------------
    # advanced_mode
    # ------------------------------------------------------------------

    @property
    def advanced_mode(self) -> bool:
        """Whether advanced mode is currently active."""
        with self._lock:
            return self._advanced_mode

    @advanced_mode.setter
    def advanced_mode(self, value: bool) -> None:
        with self._lock:
            self._advanced_mode = value
        self._notify()

    # ------------------------------------------------------------------
    # window_geometry / window_state
    # ------------------------------------------------------------------

    @property
    def window_geometry(self) -> bytes | None:
        """Serialised Qt window geometry (QByteArray as bytes), or None."""
        with self._lock:
            return self._window_geometry

    @window_geometry.setter
    def window_geometry(self, value: bytes | None) -> None:
        with self._lock:
            self._window_geometry = value

    @property
    def window_state(self) -> bytes | None:
        """Serialised Qt window state (QByteArray as bytes), or None."""
        with self._lock:
            return self._window_state

    @window_state.setter
    def window_state(self, value: bytes | None) -> None:
        with self._lock:
            self._window_state = value

    # ------------------------------------------------------------------
    # health
    # ------------------------------------------------------------------

    @property
    def health(self) -> AppHealth:
        """Overall application health."""
        with self._lock:
            return self._health

    @health.setter
    def health(self, value: AppHealth) -> None:
        with self._lock:
            self._health = value
        self._notify()

    # ------------------------------------------------------------------
    # module_health
    # ------------------------------------------------------------------

    def set_module_health(self, record: ModuleHealth) -> None:
        """Record or update health status for a module."""
        with self._lock:
            self._module_health[record.module_id] = record
        self._notify()

    def get_module_health(self, module_id: str) -> ModuleHealth | None:
        """Return the health record for a module, or None if not set."""
        with self._lock:
            return self._module_health.get(module_id)

    def all_module_health(self) -> list[ModuleHealth]:
        """Return all module health records as a list."""
        with self._lock:
            return list(self._module_health.values())

    # ------------------------------------------------------------------
    # last_clean_shutdown
    # ------------------------------------------------------------------

    @property
    def last_clean_shutdown(self) -> bool:
        """True if the previous session ended cleanly (no crash marker found)."""
        with self._lock:
            return self._last_clean_shutdown

    @last_clean_shutdown.setter
    def last_clean_shutdown(self, value: bool) -> None:
        with self._lock:
            self._last_clean_shutdown = value
