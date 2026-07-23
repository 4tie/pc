"""Simple typed dependency injection container.

Services are registered against their interface type and resolved by that
type. This prevents hidden dependencies and makes the service graph explicit.

Registration is expected to happen once during bootstrap. Resolving an
unregistered service raises KeyError rather than returning None so that
missing dependencies are caught immediately at startup.
"""

from __future__ import annotations

from typing import Any, TypeVar

T = TypeVar("T")


class DependencyContainer:
    """A minimal typed service registry supporting register and resolve."""

    def __init__(self) -> None:
        self._services: dict[type, Any] = {}

    def register(self, interface: type[T], instance: T) -> None:
        """Register an instance for the given interface type.

        Raises KeyError if a service for this interface is already registered.
        Each interface may only have one registered implementation.
        """
        if interface in self._services:
            raise KeyError(
                f"Service already registered for: {interface.__name__}. "
                "Unregister the existing service before registering a new one."
            )
        self._services[interface] = instance

    def resolve(self, interface: type[T]) -> T:
        """Resolve and return a registered service instance.

        Raises KeyError if no service is registered for the interface.
        """
        if interface not in self._services:
            raise KeyError(
                f"No service registered for: {interface.__name__}. "
                "Ensure the service is registered in bootstrap before resolving."
            )
        result: T = self._services[interface]
        return result

    def is_registered(self, interface: type) -> bool:
        """Return True if a service is registered for the given interface."""
        return interface in self._services

    def registered_types(self) -> list[type]:
        """Return all registered interface types."""
        return list(self._services.keys())

    def registration_count(self) -> int:
        """Return the number of registered services."""
        return len(self._services)
