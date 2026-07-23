"""Background task model and service — pure Python, no Qt dependency.

``TaskService`` tracks submitted background tasks and notifies listeners
when task state changes.  Qt widgets use the change callbacks to update
their display without polling.
"""

from __future__ import annotations

import contextlib
import threading
import uuid
from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime
from enum import Enum, auto


class TaskStatus(Enum):
    """Lifecycle status of a background task."""

    PENDING = auto()
    """Task is queued but has not started yet."""

    RUNNING = auto()
    """Task is actively executing."""

    SUCCEEDED = auto()
    """Task completed successfully."""

    FAILED = auto()
    """Task terminated with an error."""

    CANCELLED = auto()
    """Task was cancelled by the user or system."""


def _is_terminal(status: TaskStatus) -> bool:
    return status in (TaskStatus.SUCCEEDED, TaskStatus.FAILED, TaskStatus.CANCELLED)


@dataclass
class BackgroundTaskRecord:
    """Record describing a single background task."""

    task_id: str
    name: str
    module: str
    status: TaskStatus
    progress_pct: int  # 0–100; -1 means indeterminate
    start_time: datetime
    error_detail: str
    supports_cancel: bool

    def is_active(self) -> bool:
        """Return True if the task has not reached a terminal state."""
        return not _is_terminal(self.status)

    def is_terminal(self) -> bool:
        """Return True if the task is in a terminal state."""
        return _is_terminal(self.status)


class TaskService:
    """Service for submitting and tracking background tasks.

    Thread-safe.  Change listeners are called without holding the internal
    lock so that listeners may safely call back into the service.

    Example::

        svc = TaskService()
        svc.add_change_listener(update_task_ui)
        task_id = svc.submit(name="Scanning drivers", module="drivers")
        # ... background thread runs ...
        svc.set_progress(task_id, 50)
        svc.complete(task_id)
    """

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._tasks: dict[str, BackgroundTaskRecord] = {}
        self._listeners: list[Callable[[], None]] = []

    # ------------------------------------------------------------------
    # Submitting
    # ------------------------------------------------------------------

    def submit(
        self,
        *,
        name: str,
        module: str,
        supports_cancel: bool = False,
        progress_pct: int = -1,
    ) -> str:
        """Register a new background task and return its task_id.

        The task starts in ``RUNNING`` status.
        """
        if not name:
            raise ValueError("Task name must not be empty.")
        if not module:
            raise ValueError("Task module must not be empty.")

        task_id = str(uuid.uuid4())
        record = BackgroundTaskRecord(
            task_id=task_id,
            name=name,
            module=module,
            status=TaskStatus.RUNNING,
            progress_pct=progress_pct,
            start_time=datetime.now(),  # noqa: DTZ005
            error_detail="",
            supports_cancel=supports_cancel,
        )

        with self._lock:
            self._tasks[task_id] = record

        self._notify_listeners()
        return task_id

    # ------------------------------------------------------------------
    # State transitions
    # ------------------------------------------------------------------

    def set_progress(self, task_id: str, progress_pct: int) -> None:
        """Update the progress percentage (0–100) for a running task."""
        with self._lock:
            record = self._tasks.get(task_id)
            if record is None or record.is_terminal():
                return
            record.progress_pct = max(0, min(100, progress_pct))

        self._notify_listeners()

    def complete(self, task_id: str) -> None:
        """Mark a task as successfully completed."""
        self._transition(task_id, TaskStatus.SUCCEEDED)

    def fail(self, task_id: str, error_detail: str = "") -> None:
        """Mark a task as failed, optionally with error details."""
        with self._lock:
            record = self._tasks.get(task_id)
            if record is None or record.is_terminal():
                return
            record.status = TaskStatus.FAILED
            record.error_detail = error_detail

        self._notify_listeners()

    def cancel(self, task_id: str) -> None:
        """Cancel a task.  No-op if the task is already in a terminal state."""
        self._transition(task_id, TaskStatus.CANCELLED)

    def _transition(self, task_id: str, new_status: TaskStatus) -> None:
        with self._lock:
            record = self._tasks.get(task_id)
            if record is None or record.is_terminal():
                return
            record.status = new_status

        self._notify_listeners()

    # ------------------------------------------------------------------
    # Querying
    # ------------------------------------------------------------------

    def list_active(self) -> list[BackgroundTaskRecord]:
        """Return all non-terminal tasks, oldest first."""
        with self._lock:
            active = [t for t in self._tasks.values() if t.is_active()]
        return sorted(active, key=lambda t: t.start_time)

    def list_all(self) -> list[BackgroundTaskRecord]:
        """Return all tasks (active and terminal), oldest first."""
        with self._lock:
            all_tasks = list(self._tasks.values())
        return sorted(all_tasks, key=lambda t: t.start_time)

    def get(self, task_id: str) -> BackgroundTaskRecord | None:
        """Return the task record with the given ID, or None."""
        with self._lock:
            return self._tasks.get(task_id)

    def active_count(self) -> int:
        """Return the number of active (non-terminal) tasks."""
        with self._lock:
            return sum(1 for t in self._tasks.values() if t.is_active())

    # ------------------------------------------------------------------
    # Change listeners
    # ------------------------------------------------------------------

    def add_change_listener(self, callback: Callable[[], None]) -> None:
        """Register a callback invoked after any task state change."""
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
