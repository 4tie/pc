"""Unit tests for the notification model and service."""

from __future__ import annotations

import pytest

from windows_control_center.ui.notifications.model import (
    NotificationLevel,
    NotificationService,
)


@pytest.mark.unit
class TestNotificationServicePost:
    def test_post_returns_string_id(self) -> None:
        svc = NotificationService()
        nid = svc.post(
            level=NotificationLevel.INFO,
            title="Hello",
            message="world",
            module_origin="test",
        )
        assert isinstance(nid, str)
        assert len(nid) > 0

    def test_posted_notification_is_active(self) -> None:
        svc = NotificationService()
        nid = svc.post(
            level=NotificationLevel.INFO,
            title="Active",
            message="",
            module_origin="test",
        )
        active = svc.list_active()
        assert any(n.notification_id == nid for n in active)

    def test_empty_title_raises(self) -> None:
        svc = NotificationService()
        with pytest.raises(ValueError, match="title"):
            svc.post(
                level=NotificationLevel.INFO,
                title="",
                message="msg",
                module_origin="test",
            )

    def test_empty_module_origin_raises(self) -> None:
        svc = NotificationService()
        with pytest.raises(ValueError, match="module_origin"):
            svc.post(
                level=NotificationLevel.INFO,
                title="T",
                message="msg",
                module_origin="",
            )

    def test_unique_ids_per_post(self) -> None:
        svc = NotificationService()
        ids = {
            svc.post(level=NotificationLevel.INFO, title="T", message="", module_origin="x")
            for _ in range(10)
        }
        assert len(ids) == 10

    def test_auto_dismiss_default_for_info(self) -> None:
        svc = NotificationService()
        nid = svc.post(level=NotificationLevel.INFO, title="T", message="", module_origin="x")
        n = svc.get(nid)
        assert n is not None
        assert n.auto_dismiss_seconds > 0

    def test_auto_dismiss_default_for_error_is_zero(self) -> None:
        svc = NotificationService()
        nid = svc.post(level=NotificationLevel.ERROR, title="E", message="", module_origin="x")
        n = svc.get(nid)
        assert n is not None
        assert n.auto_dismiss_seconds == 0

    def test_custom_auto_dismiss_overrides_default(self) -> None:
        svc = NotificationService()
        nid = svc.post(
            level=NotificationLevel.INFO,
            title="T",
            message="",
            module_origin="x",
            auto_dismiss_seconds=99,
        )
        n = svc.get(nid)
        assert n is not None
        assert n.auto_dismiss_seconds == 99

    def test_notification_has_action_when_provided(self) -> None:
        svc = NotificationService()
        nid = svc.post(
            level=NotificationLevel.ACTION_REQUIRED,
            title="Act",
            message="",
            module_origin="x",
            action_label="Fix now",
            action_callback=lambda: None,
        )
        n = svc.get(nid)
        assert n is not None
        assert n.has_action() is True

    def test_notification_no_action_by_default(self) -> None:
        svc = NotificationService()
        nid = svc.post(level=NotificationLevel.INFO, title="T", message="", module_origin="x")
        n = svc.get(nid)
        assert n is not None
        assert n.has_action() is False


@pytest.mark.unit
class TestNotificationServiceDismiss:
    def test_dismiss_removes_from_active(self) -> None:
        svc = NotificationService()
        nid = svc.post(level=NotificationLevel.INFO, title="T", message="", module_origin="x")
        svc.dismiss(nid)
        active = svc.list_active()
        assert not any(n.notification_id == nid for n in active)

    def test_dismiss_unknown_id_is_noop(self) -> None:
        svc = NotificationService()
        svc.dismiss("no-such-id")  # must not raise

    def test_dismiss_all_clears_active(self) -> None:
        svc = NotificationService()
        for i in range(5):
            svc.post(level=NotificationLevel.INFO, title=f"N{i}", message="", module_origin="x")
        svc.dismiss_all()
        assert svc.list_active() == []

    def test_dismissed_still_in_list_all(self) -> None:
        svc = NotificationService()
        nid = svc.post(level=NotificationLevel.INFO, title="T", message="", module_origin="x")
        svc.dismiss(nid)
        all_notes = svc.list_all()
        assert any(n.notification_id == nid for n in all_notes)

    def test_active_count_decrements_on_dismiss(self) -> None:
        svc = NotificationService()
        svc.post(level=NotificationLevel.INFO, title="A", message="", module_origin="x")
        nid2 = svc.post(level=NotificationLevel.WARNING, title="B", message="", module_origin="x")
        assert svc.active_count() == 2
        svc.dismiss(nid2)
        assert svc.active_count() == 1


@pytest.mark.unit
class TestNotificationServiceListeners:
    def test_listener_called_on_post(self) -> None:
        svc = NotificationService()
        calls: list[int] = []
        svc.add_change_listener(lambda: calls.append(1))
        svc.post(level=NotificationLevel.INFO, title="T", message="", module_origin="x")
        assert len(calls) == 1

    def test_listener_called_on_dismiss(self) -> None:
        svc = NotificationService()
        nid = svc.post(level=NotificationLevel.INFO, title="T", message="", module_origin="x")
        calls: list[int] = []
        svc.add_change_listener(lambda: calls.append(1))
        svc.dismiss(nid)
        assert len(calls) == 1

    def test_remove_listener_stops_calls(self) -> None:
        svc = NotificationService()
        calls: list[int] = []

        def cb() -> None:
            calls.append(1)

        svc.add_change_listener(cb)
        svc.remove_change_listener(cb)
        svc.post(level=NotificationLevel.INFO, title="T", message="", module_origin="x")
        assert calls == []


@pytest.mark.unit
class TestNotificationLevels:
    @pytest.mark.parametrize(
        "level",
        [
            NotificationLevel.INFO,
            NotificationLevel.SUCCESS,
            NotificationLevel.WARNING,
            NotificationLevel.ERROR,
            NotificationLevel.PROGRESS,
            NotificationLevel.ACTION_REQUIRED,
        ],
    )
    def test_all_levels_accepted(self, level: NotificationLevel) -> None:
        svc = NotificationService()
        nid = svc.post(level=level, title="T", message="", module_origin="test")
        assert svc.get(nid) is not None
