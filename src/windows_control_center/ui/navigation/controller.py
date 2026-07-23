"""Navigation controller — pure Python, no Qt dependency.

``NavigationController`` reads the ``ModuleRegistry`` and manages the
mapping from module ID to view widget.  Views are created lazily on first
navigation and cached for subsequent visits.

The controller accepts a ``view_factory`` callable for AVAILABLE modules
and separate factories for PLANNED and errored modules.  This keeps the
controller testable without a running Qt application.
"""

from __future__ import annotations

import uuid
from collections.abc import Callable
from typing import Any

import structlog

from windows_control_center.modules.registry import (
    ModuleAvailability,
    ModuleDescriptor,
    ModuleRegistry,
)

_log: Any = structlog.get_logger(__name__)


# A view factory callable: receives a ModuleDescriptor and returns a view object.
ViewFactory = Callable[[ModuleDescriptor], Any]


class NavigationController:
    """Manages navigation state and lazy view creation.

    Views are created on first access and cached thereafter.  A failed view
    factory is caught, logged with a correlation ID, and replaced with an
    error view — the failure does not propagate to the caller.

    Args:
        registry: The locked ``ModuleRegistry`` from the DI container.
        view_factory: Called with a ``ModuleDescriptor`` to create the view
            for AVAILABLE modules.
        planned_view_factory: Called with a ``ModuleDescriptor`` to produce
            the "not yet implemented" placeholder view.
        error_view_factory: Called with ``(ModuleDescriptor, correlation_id)``
            when a view factory raises an exception.
    """

    def __init__(
        self,
        registry: ModuleRegistry,
        view_factory: ViewFactory,
        planned_view_factory: ViewFactory,
        error_view_factory: Callable[[ModuleDescriptor, str], Any],
    ) -> None:
        self._registry = registry
        self._view_factory = view_factory
        self._planned_view_factory = planned_view_factory
        self._error_view_factory = error_view_factory

        self._view_cache: dict[str, Any] = {}
        self._active_module_id: str = "home"

    # ------------------------------------------------------------------
    # Active module
    # ------------------------------------------------------------------

    @property
    def active_module_id(self) -> str:
        """The currently selected module ID."""
        return self._active_module_id

    def navigate_to(self, module_id: str) -> Any:
        """Navigate to the module identified by ``module_id``.

        Returns:
            The view object for the module.  On the first visit the view is
            created and cached.  On subsequent visits the cached view is
            returned directly.

        Raises:
            KeyError: If no module with ``module_id`` is registered.
        """
        descriptor = self._registry.get(module_id)  # raises KeyError if unknown
        self._active_module_id = module_id
        return self._get_or_create_view(descriptor)

    # ------------------------------------------------------------------
    # Module listing (for sidebar population)
    # ------------------------------------------------------------------

    def all_descriptors(self) -> list[ModuleDescriptor]:
        """Return all registered descriptors ordered for navigation display."""
        return self._registry.list_all()

    def groups(self) -> dict[str, list[ModuleDescriptor]]:
        """Return descriptors grouped by ``nav_group``, preserving nav_order."""
        result: dict[str, list[ModuleDescriptor]] = {}
        for descriptor in self._registry.list_all():
            result.setdefault(descriptor.nav_group, []).append(descriptor)
        return result

    # ------------------------------------------------------------------
    # Private helpers
    # ------------------------------------------------------------------

    def _get_or_create_view(self, descriptor: ModuleDescriptor) -> Any:
        if descriptor.module_id in self._view_cache:
            return self._view_cache[descriptor.module_id]

        view = self._create_view(descriptor)
        self._view_cache[descriptor.module_id] = view
        return view

    def _create_view(self, descriptor: ModuleDescriptor) -> Any:
        """Create the appropriate view for a descriptor, never raising."""
        if descriptor.availability == ModuleAvailability.AVAILABLE:
            return self._safe_create(descriptor)
        # Any non-AVAILABLE status gets the planned/unavailable view.
        try:
            return self._planned_view_factory(descriptor)
        except Exception as exc:  # noqa: BLE001
            correlation_id = str(uuid.uuid4())
            _log.error(
                "planned_view_factory_failed",
                module_id=descriptor.module_id,
                error=str(exc),
                correlation_id=correlation_id,
            )
            return self._error_view_factory(descriptor, correlation_id)

    def _safe_create(self, descriptor: ModuleDescriptor) -> Any:
        """Call the view factory and return the result, falling back to an error view."""
        try:
            return self._view_factory(descriptor)
        except Exception as exc:  # noqa: BLE001
            correlation_id = str(uuid.uuid4())
            _log.error(
                "view_factory_failed",
                module_id=descriptor.module_id,
                error=str(exc),
                correlation_id=correlation_id,
            )
            return self._error_view_factory(descriptor, correlation_id)
