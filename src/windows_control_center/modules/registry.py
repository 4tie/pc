"""Module registry for Windows Control Center feature modules.

Modules are registered by their descriptor at startup. Navigation, lazy
loading, and availability checks all operate against the registry rather
than hardcoded lists. Adding a new module only requires registering it here.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum, auto


class ModuleAvailability(Enum):
    """Availability status for a registered module."""

    AVAILABLE = auto()
    """Module is implemented and available on this platform."""

    PLANNED = auto()
    """Module is scheduled for a later implementation phase."""

    UNAVAILABLE_PLATFORM = auto()
    """Module exists but the current platform does not support it."""

    UNAVAILABLE_PERMISSION = auto()
    """Module requires permissions the current user does not have."""

    UNAVAILABLE_FEATURE_FLAG = auto()
    """Module is gated behind a feature flag that is not enabled."""

    UNAVAILABLE_DEPENDENCY = auto()
    """Module depends on a Windows feature that is not available."""


@dataclass
class ModuleDescriptor:
    """Describes a registered feature module and its availability."""

    module_id: str
    """Unique stable identifier (snake_case). Never change after first release."""

    display_name: str
    """Human-readable name shown in navigation."""

    icon_ref: str = ""
    """Resource reference for the navigation icon."""

    feature_flag: str | None = None
    """Feature flag key that gates this module, or None if always enabled."""

    availability: ModuleAvailability = ModuleAvailability.AVAILABLE
    """Current availability status."""

    required_phase: int | None = None
    """Implementation phase in which this module will be available."""

    nav_group: str = "main"
    """Navigation group for sidebar organisation."""

    nav_order: int = 0
    """Sort order within the navigation group."""

    unavailability_reason: str = ""
    """Human-readable explanation when not AVAILABLE."""


class ModuleRegistry:
    """Registry for discovering and managing feature modules.

    Modules are registered once at startup. The registry is read-only after
    initial registration to prevent accidental mutation during operation.
    """

    def __init__(self) -> None:
        self._modules: dict[str, ModuleDescriptor] = {}
        self._locked = False

    def register(self, descriptor: ModuleDescriptor) -> None:
        """Register a module descriptor.

        Raises KeyError if a module with the same ID is already registered.
        Raises RuntimeError if the registry has been locked.
        """
        if self._locked:
            raise RuntimeError(
                f"Cannot register module {descriptor.module_id!r}: "
                "the registry has been locked."
            )
        if descriptor.module_id in self._modules:
            raise KeyError(
                f"Module already registered: {descriptor.module_id!r}"
            )
        self._modules[descriptor.module_id] = descriptor

    def lock(self) -> None:
        """Prevent further registrations. Call after all modules are registered."""
        self._locked = True

    def get(self, module_id: str) -> ModuleDescriptor:
        """Return the descriptor for a registered module.

        Raises KeyError if no module with the given ID is registered.
        """
        if module_id not in self._modules:
            raise KeyError(f"No module registered with ID: {module_id!r}")
        return self._modules[module_id]

    def list_all(self) -> list[ModuleDescriptor]:
        """Return all registered modules ordered by nav_group and nav_order."""
        return sorted(
            self._modules.values(),
            key=lambda m: (m.nav_group, m.nav_order, m.display_name),
        )

    def list_available(self) -> list[ModuleDescriptor]:
        """Return only modules whose availability is AVAILABLE."""
        return [
            m for m in self.list_all()
            if m.availability == ModuleAvailability.AVAILABLE
        ]

    def is_registered(self, module_id: str) -> bool:
        """Return True if a module with this ID is registered."""
        return module_id in self._modules

    def count(self) -> int:
        """Return the total number of registered modules."""
        return len(self._modules)
