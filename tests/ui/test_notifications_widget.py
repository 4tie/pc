"""UI tests for notification widgets."""

from __future__ import annotations

import pytest

from windows_control_center.ui.notifications.model import NotificationLevel, NotificationService


@pytest.mark.ui
class TestNotificationBanner:
    def test_banner_creates_without_error(self, qtbot: object) -> None:
        from windows_control_center.ui.notifications.widget import NotificationBanner

        svc = NotificationService()
        nid = svc.post(
            level=NotificationLevel.INFO,
            title="Test",
            message="Test message",
            module_origin="test",
        )
        n = svc.get(nid)
        assert n is not None
        banner = NotificationBanner(n)
        assert banner is not None

    def test_banner_dismiss_emits_signal(self, qtbot: object) -> None:
        from windows_control_center.ui.notifications.widget import NotificationBanner

        svc = NotificationService()
        nid = svc.post(
            level=NotificationLevel.ERROR,
            title="Error",
            message="Something failed",
            module_origin="test",
        )
        n = svc.get(nid)
        assert n is not None

        dismissed_ids: list[str] = []
        banner = NotificationBanner(n)
        banner.dismissed.connect(dismissed_ids.append)

        # Find and click the close button
        from PySide6.QtWidgets import QPushButton
        buttons = banner.findChildren(QPushButton)
        close_btn = next(b for b in buttons if b.accessibleName() == "Dismiss notification")
        close_btn.click()

        assert nid in dismissed_ids

    def test_banner_with_action_shows_action_button(self, qtbot: object) -> None:
        from PySide6.QtWidgets import QPushButton

        from windows_control_center.ui.notifications.widget import NotificationBanner

        svc = NotificationService()
        nid = svc.post(
            level=NotificationLevel.ACTION_REQUIRED,
            title="Action needed",
            message="Do something",
            module_origin="test",
            action_label="Fix it",
            action_callback=lambda: None,
        )
        n = svc.get(nid)
        assert n is not None
        banner = NotificationBanner(n)
        buttons = banner.findChildren(QPushButton)
        labels = [b.text() for b in buttons]
        assert "Fix it" in labels


@pytest.mark.ui
class TestNotificationStack:
    def test_stack_creates_without_error(self, qtbot: object) -> None:
        from windows_control_center.ui.notifications.widget import NotificationStack

        svc = NotificationService()
        stack = NotificationStack(svc)
        assert stack is not None

    def test_stack_shows_banner_on_post(self, qtbot: object) -> None:
        from windows_control_center.ui.notifications.widget import (
            NotificationBanner,
            NotificationStack,
        )

        svc = NotificationService()
        stack = NotificationStack(svc)

        svc.post(level=NotificationLevel.INFO, title="Hello", message="", module_origin="test")
        banners = stack.findChildren(NotificationBanner)
        assert len(banners) == 1

    def test_stack_limits_to_max_visible(self, qtbot: object) -> None:
        from windows_control_center.ui.notifications.widget import (
            MAX_VISIBLE,
            NotificationBanner,
            NotificationStack,
        )

        svc = NotificationService()
        stack = NotificationStack(svc)

        for i in range(MAX_VISIBLE + 3):
            svc.post(
                level=NotificationLevel.WARNING,
                title=f"N{i}",
                message="",
                module_origin="test",
                auto_dismiss_seconds=0,
            )

        banners = stack.findChildren(NotificationBanner)
        assert len(banners) <= MAX_VISIBLE

    def test_stack_hides_when_empty(self, qtbot: object) -> None:
        from windows_control_center.ui.notifications.widget import NotificationStack

        svc = NotificationService()
        stack = NotificationStack(svc)
        # No notifications — stack should be hidden
        assert not stack.isVisible()
