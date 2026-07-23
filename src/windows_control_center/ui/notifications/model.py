"""Notification model and service — pure Python, no Qt dependency.

The ``NotificationService`` is registered in the ``DependencyContainer``
during bootstrap and can be used from any layer that holds a reference to
the container.  Qt widgets subscribe to change callbacks to update their
display.
"""

from __future__ import annotations

import contextlib
import threading
import uuid
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum, auto


class NotificationLevel(Enum):
    """Severity / type of a notification."""

    INFO = auto()
    SUCCESS = auto()
    WARNING = auto()
    ERROR = auto()
    PROGRESS = auto()
    ACTION_REQUIRED = auto()


# Levels that should auto-dismiss after a timeout (unless overridden).
_AUTO_DISMISS_DEFAULTS: dict[NotificationLevel, int] = {
    NotificationLevel.INFO: 5,
    NotificationLevel.SUCCESS: 4,
    NotificationLevel.WARNING: 0,      # 0 = no auto-dismiss
    NotificationLevel.ERROR: 0,
    NotificationLevel.PROGRESS: 0,
    NotificationLevel.ACTION_REQUIRED: 0,
}


@dataclass
class Notification:
    """A single notification entry.

    ``auto_dismiss_seconds`` of 0 means the notification must be manually
    dismissed.  Positive values indicate the number of seconds before the
    service automatically dismisses it.
    """

    notification_id: str
    level: NotificationLevel
    title: str
    message: str
    timestamp: datetime
    module_origin: str
    correlation_id: str
    action_label: str = ""
    action_callback: Callable[[], None] | None = field(default=None, repr=False)
    auto_dismiss_seconds: int = 0
    dismissed: bool = False

    def has_action(self) -> bool:
        """Return True if this notification has an associated action."""
        return bool(self.action_label and self.action_callback is not None)


class NotificationService:
    """Service for posting and managing application notifications.

    Thread-safe.  Change listeners are called without holding the internal
    lock so that listeners may safely call back into the service.

    Example::

        svc = NotificationService()
        svc.add_change_listener(update_ui)
        svc.post(
            level=NotificationLevel.ERROR,
            title="Connection lost",
            message="Could not reach the Windows Update service.",
            module_origin="windows_update",
        )
    """

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._notifications: dict[str, Notification] = {}
        self._listeners: list[Callable[[], None]] = []

    # ------------------------------------------------------------------
    # Posting
    # ------------------------------------------------------------------

    def post(
        self,
        *,
        level: NotificationLevel,
        title: str,
        message: str,
        module_origin: str,
        correlation_id: str | None = None,
        action_label: str = "",
        action_callback: Callable[[], None] | None = None,
        auto_dismiss_seconds: int | None = None,
    ) -> str:
        """Create and store a new notification.

        Returns:
            The ``notification_id`` of the created notification.
        """
        if not title:
            raise ValueError("Notification title must not be empty.")
        if not module_origin:
            raise ValueError("Notification module_origin must not be empty.")

        nid = str(uuid.uuid4())
        dismiss_seconds = (
            auto_dismiss_seconds
            if auto_dismiss_seconds is not None
            else _AUTO_DISMISS_DEFAULTS.get(level, 0)
        )

        notification = Notification(
            notification_id=nid,
            level=level,
            title=title,
            message=message,
            timestamp=datetime.now(),  # noqa: DTZ005 — local time is correct for display
            module_origin=module_origin,
            correlation_id=correlation_id or str(uuid.uuid4()),
            action_label=action_label,
            action_callback=action_callback,
            auto_dismiss_seconds=dismiss_seconds,
            dismissed=False,
        )

        with self._lock:
            self._notifications[nid] = notification

        self._notify_listeners()
        return nid

    # ------------------------------------------------------------------
    # Dismissal
    # ------------------------------------------------------------------

    def dismiss(self, notification_id: str) -> None:
        """Mark a notification as dismissed.  No-op if ID is not found."""
        with self._lock:
            notification = self._notifications.get(notification_id)
            if notification is None or notification.dismissed:
                return
            notification.dismissed = True

        self._notify_listeners()

    def dismiss_all(self) -> None:
        """Dismiss all currently active notifications."""
        with self._lock:
            for notification in self._notifications.values():
                notification.dismissed = True

        self._notify_listeners()

    # ------------------------------------------------------------------
    # Querying
    # ------------------------------------------------------------------

    def list_active(self) -> list[Notification]:
        """Return all non-dismissed notifications, newest first."""
        with self._lock:
            active = [n for n in self._notifications.values() if not n.dismissed]
        return sorted(active, key=lambda n: n.timestamp, reverse=True)

    def list_all(self) -> list[Notification]:
        """Return all notifications including dismissed, newest first."""
        with self._lock:
            all_notifications = list(self._notifications.values())
        return sorted(all_notifications, key=lambda n: n.timestamp, reverse=True)

    def get(self, notification_id: str) -> Notification | None:
        """Return the notification with the given ID, or None."""
        with self._lock:
            return self._notifications.get(notification_id)

    def active_count(self) -> int:
        """Return the number of non-dismissed notifications."""
        with self._lock:
            return sum(1 for n in self._notifications.values() if not n.dismissed)

    # ------------------------------------------------------------------
    # Change listeners
    # ------------------------------------------------------------------

    def add_change_listener(self, callback: Callable[[], None]) -> None:
        """Register a callback invoked after any notification change."""
        with self._lock:
            self._listeners.append(callback)

    def remove_change_listener(self, callback: Callable[[], None]) -> None:
        """Remove a change listener.  No-op if not found."""
        with self._lock, contextlib.suppress(ValueError):
            self._listeners.remove(callback)

    def _notify_listeners(self) -> None:
        with self._lock:
            listeners = list(self._listeners)
        for cb in listeners:
            cb()
