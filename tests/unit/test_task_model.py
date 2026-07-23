"""Unit tests for the background task model and service."""

from __future__ import annotations

import pytest

from windows_control_center.ui.tasks.model import TaskService, TaskStatus


@pytest.mark.unit
class TestTaskServiceSubmit:
    def test_submit_returns_string_id(self) -> None:
        svc = TaskService()
        tid = svc.submit(name="Scan", module="drivers")
        assert isinstance(tid, str)
        assert len(tid) > 0

    def test_submitted_task_is_running(self) -> None:
        svc = TaskService()
        tid = svc.submit(name="Scan", module="drivers")
        record = svc.get(tid)
        assert record is not None
        assert record.status == TaskStatus.RUNNING

    def test_submit_empty_name_raises(self) -> None:
        svc = TaskService()
        with pytest.raises(ValueError, match="name"):
            svc.submit(name="", module="drivers")

    def test_submit_empty_module_raises(self) -> None:
        svc = TaskService()
        with pytest.raises(ValueError, match="module"):
            svc.submit(name="Scan", module="")

    def test_active_count_increments(self) -> None:
        svc = TaskService()
        assert svc.active_count() == 0
        svc.submit(name="A", module="m")
        assert svc.active_count() == 1
        svc.submit(name="B", module="m")
        assert svc.active_count() == 2

    def test_is_active_on_running_task(self) -> None:
        svc = TaskService()
        tid = svc.submit(name="X", module="m")
        record = svc.get(tid)
        assert record is not None
        assert record.is_active() is True


@pytest.mark.unit
class TestTaskServiceTransitions:
    def test_complete_sets_succeeded(self) -> None:
        svc = TaskService()
        tid = svc.submit(name="X", module="m")
        svc.complete(tid)
        record = svc.get(tid)
        assert record is not None
        assert record.status == TaskStatus.SUCCEEDED

    def test_fail_sets_failed(self) -> None:
        svc = TaskService()
        tid = svc.submit(name="X", module="m")
        svc.fail(tid, error_detail="boom")
        record = svc.get(tid)
        assert record is not None
        assert record.status == TaskStatus.FAILED
        assert record.error_detail == "boom"

    def test_cancel_sets_cancelled(self) -> None:
        svc = TaskService()
        tid = svc.submit(name="X", module="m", supports_cancel=True)
        svc.cancel(tid)
        record = svc.get(tid)
        assert record is not None
        assert record.status == TaskStatus.CANCELLED

    def test_complete_decrements_active_count(self) -> None:
        svc = TaskService()
        tid = svc.submit(name="X", module="m")
        assert svc.active_count() == 1
        svc.complete(tid)
        assert svc.active_count() == 0

    def test_double_complete_is_noop(self) -> None:
        svc = TaskService()
        tid = svc.submit(name="X", module="m")
        svc.complete(tid)
        svc.complete(tid)  # must not raise
        record = svc.get(tid)
        assert record is not None
        assert record.status == TaskStatus.SUCCEEDED

    def test_is_terminal_after_complete(self) -> None:
        svc = TaskService()
        tid = svc.submit(name="X", module="m")
        svc.complete(tid)
        record = svc.get(tid)
        assert record is not None
        assert record.is_terminal() is True

    def test_set_progress(self) -> None:
        svc = TaskService()
        tid = svc.submit(name="X", module="m")
        svc.set_progress(tid, 42)
        record = svc.get(tid)
        assert record is not None
        assert record.progress_pct == 42

    def test_set_progress_clamped_to_100(self) -> None:
        svc = TaskService()
        tid = svc.submit(name="X", module="m")
        svc.set_progress(tid, 999)
        record = svc.get(tid)
        assert record is not None
        assert record.progress_pct == 100

    def test_set_progress_clamped_to_0(self) -> None:
        svc = TaskService()
        tid = svc.submit(name="X", module="m")
        svc.set_progress(tid, -50)
        record = svc.get(tid)
        assert record is not None
        assert record.progress_pct == 0

    def test_set_progress_on_terminal_is_noop(self) -> None:
        svc = TaskService()
        tid = svc.submit(name="X", module="m")
        svc.complete(tid)
        svc.set_progress(tid, 50)  # must not raise or change status
        record = svc.get(tid)
        assert record is not None
        assert record.status == TaskStatus.SUCCEEDED


@pytest.mark.unit
class TestTaskServiceQuerying:
    def test_list_active_excludes_terminal(self) -> None:
        svc = TaskService()
        tid1 = svc.submit(name="A", module="m")
        tid2 = svc.submit(name="B", module="m")
        svc.complete(tid1)
        active = svc.list_active()
        assert all(t.task_id != tid1 for t in active)
        assert any(t.task_id == tid2 for t in active)

    def test_list_all_includes_terminal(self) -> None:
        svc = TaskService()
        tid = svc.submit(name="A", module="m")
        svc.complete(tid)
        all_tasks = svc.list_all()
        assert any(t.task_id == tid for t in all_tasks)

    def test_get_unknown_returns_none(self) -> None:
        svc = TaskService()
        assert svc.get("no-such-id") is None


@pytest.mark.unit
class TestTaskServiceListeners:
    def test_listener_called_on_submit(self) -> None:
        svc = TaskService()
        calls: list[int] = []
        svc.add_change_listener(lambda: calls.append(1))
        svc.submit(name="X", module="m")
        assert len(calls) == 1

    def test_listener_called_on_complete(self) -> None:
        svc = TaskService()
        tid = svc.submit(name="X", module="m")
        calls: list[int] = []
        svc.add_change_listener(lambda: calls.append(1))
        svc.complete(tid)
        assert len(calls) == 1

    def test_remove_listener(self) -> None:
        svc = TaskService()
        calls: list[int] = []

        def cb() -> None:
            calls.append(1)

        svc.add_change_listener(cb)
        svc.remove_change_listener(cb)
        svc.submit(name="X", module="m")
        assert calls == []
