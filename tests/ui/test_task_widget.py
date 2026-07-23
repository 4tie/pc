"""UI tests for task widgets."""

from __future__ import annotations

import pytest

from windows_control_center.ui.tasks.model import TaskService


@pytest.mark.ui
class TestTaskStatusBar:
    def test_status_bar_creates(self, qtbot: object) -> None:
        from windows_control_center.ui.tasks.widget import TaskStatusBar

        svc = TaskService()
        bar = TaskStatusBar(svc)
        assert bar is not None

    def test_status_bar_shows_no_tasks_when_empty(self, qtbot: object) -> None:
        from PySide6.QtWidgets import QLabel

        from windows_control_center.ui.tasks.widget import TaskStatusBar

        svc = TaskService()
        bar = TaskStatusBar(svc)
        labels = bar.findChildren(QLabel)
        texts = [lbl.text() for lbl in labels]
        assert any("No tasks" in t for t in texts)

    def test_status_bar_shows_count_when_active(self, qtbot: object) -> None:
        from PySide6.QtWidgets import QLabel

        from windows_control_center.ui.tasks.widget import TaskStatusBar

        svc = TaskService()
        bar = TaskStatusBar(svc)
        svc.submit(name="Scan", module="drivers")
        svc.submit(name="Update", module="winget")
        labels = bar.findChildren(QLabel)
        texts = " ".join(lbl.text() for lbl in labels)
        assert "2" in texts

    def test_details_button_hidden_when_no_tasks(self, qtbot: object) -> None:
        from PySide6.QtWidgets import QPushButton

        from windows_control_center.ui.tasks.widget import TaskStatusBar

        svc = TaskService()
        bar = TaskStatusBar(svc)
        buttons = bar.findChildren(QPushButton)
        detail_btns = [b for b in buttons if "Details" in b.text()]
        assert all(not b.isVisible() for b in detail_btns)

    def test_details_button_visible_when_tasks_active(self, qtbot: object) -> None:
        from PySide6.QtWidgets import QPushButton

        from windows_control_center.ui.tasks.widget import TaskStatusBar

        svc = TaskService()
        bar = TaskStatusBar(svc)
        svc.submit(name="Scan", module="drivers")
        buttons = bar.findChildren(QPushButton)
        detail_btns = [b for b in buttons if "Details" in b.text()]
        assert any(b.isVisible() for b in detail_btns)

    def test_open_drawer_signal_emitted(self, qtbot: object) -> None:
        from PySide6.QtWidgets import QPushButton

        from windows_control_center.ui.tasks.widget import TaskStatusBar

        svc = TaskService()
        bar = TaskStatusBar(svc)
        svc.submit(name="Scan", module="drivers")

        signals_received: list[int] = []
        bar.open_drawer_requested.connect(lambda: signals_received.append(1))

        buttons = bar.findChildren(QPushButton)
        detail_btn = next(b for b in buttons if "Details" in b.text())
        detail_btn.click()
        assert len(signals_received) == 1


@pytest.mark.ui
class TestTaskDrawer:
    def test_drawer_creates(self, qtbot: object) -> None:
        from windows_control_center.ui.tasks.widget import TaskDrawer

        svc = TaskService()
        drawer = TaskDrawer(svc)
        assert drawer is not None

    def test_drawer_shows_empty_message_when_no_tasks(self, qtbot: object) -> None:
        from PySide6.QtWidgets import QLabel

        from windows_control_center.ui.tasks.widget import TaskDrawer

        svc = TaskService()
        drawer = TaskDrawer(svc)
        labels = drawer.findChildren(QLabel)
        texts = " ".join(lbl.text() for lbl in labels)
        assert "No background" in texts

    def test_drawer_shows_task_row_when_task_active(self, qtbot: object) -> None:
        from windows_control_center.ui.tasks.widget import TaskDrawer, _TaskRow

        svc = TaskService()
        drawer = TaskDrawer(svc)
        svc.submit(name="Driver scan", module="drivers")
        rows = drawer.findChildren(_TaskRow)
        assert len(rows) == 1

    def test_drawer_cancel_button_calls_service(self, qtbot: object) -> None:
        from PySide6.QtWidgets import QPushButton

        from windows_control_center.ui.tasks.widget import TaskDrawer

        svc = TaskService()
        drawer = TaskDrawer(svc)
        tid = svc.submit(name="Cancellable", module="m", supports_cancel=True)
        buttons = drawer.findChildren(QPushButton)
        cancel_btns = [b for b in buttons if "Cancel" in b.text()]
        assert cancel_btns
        cancel_btns[0].click()

        from windows_control_center.ui.tasks.model import TaskStatus
        record = svc.get(tid)
        assert record is not None
        assert record.status == TaskStatus.CANCELLED
