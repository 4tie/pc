"""Notification widgets for Windows Control Center.

``NotificationBanner`` renders a single notification.
``NotificationStack`` manages up to ``MAX_VISIBLE`` banners, overlaid in
the bottom-right corner of the main window.

Both widgets subscribe to the ``NotificationService`` via callbacks and
must only be used inside a running Qt application.
"""

from __future__ import annotations

from typing import Any

import structlog
from PySide6.QtCore import Qt, QTimer, Signal
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)

from windows_control_center.ui.notifications.model import Notification, NotificationService

_log: Any = structlog.get_logger(__name__)

MAX_VISIBLE = 4

_LEVEL_ICONS: dict[str, str] = {
    "INFO": "ℹ",
    "SUCCESS": "✓",
    "WARNING": "⚠",
    "ERROR": "✕",
    "PROGRESS": "↻",
    "ACTION_REQUIRED": "!",
}


class NotificationBanner(QFrame):
    """Single notification banner widget.

    Emits ``dismissed`` when the user closes it or auto-dismiss fires.
    """

    dismissed = Signal(str)  # notification_id

    def __init__(self, notification: Notification, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._notification_id = notification.notification_id
        self._auto_timer: QTimer | None = None
        self.setFrameShape(QFrame.Shape.StyledPanel)
        self.setAccessibleName(
            f"Notification: {notification.title} — {notification.level.name}"
        )
        self._build_ui(notification)
        self._start_auto_dismiss(notification)

    def _build_ui(self, n: Notification) -> None:
        layout = QHBoxLayout(self)
        layout.setContentsMargins(10, 8, 10, 8)
        layout.setSpacing(8)

        icon_text = _LEVEL_ICONS.get(n.level.name, "•")
        icon_label = QLabel(icon_text)
        icon_label.setFixedWidth(20)
        icon_label.setAlignment(Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignHCenter)
        icon_label.setAccessibleName(f"Notification level: {n.level.name}")
        layout.addWidget(icon_label)

        text_col = QVBoxLayout()
        text_col.setSpacing(2)

        title_row = QHBoxLayout()
        title_row.setSpacing(8)

        title_label = QLabel(f"<b>{n.title}</b>")
        title_label.setWordWrap(True)
        title_label.setAccessibleName(f"Notification title: {n.title}")
        title_row.addWidget(title_label, stretch=1)

        ts_label = QLabel(n.timestamp.strftime("%H:%M:%S"))
        ts_label.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignTop)
        ts_font = ts_label.font()
        ts_font.setPointSize(8)
        ts_label.setFont(ts_font)
        ts_label.setAccessibleName("Notification timestamp")
        title_row.addWidget(ts_label)

        text_col.addLayout(title_row)

        if n.message:
            msg_label = QLabel(n.message)
            msg_label.setWordWrap(True)
            msg_font = msg_label.font()
            msg_font.setPointSize(9)
            msg_label.setFont(msg_font)
            msg_label.setAccessibleName("Notification message")
            text_col.addWidget(msg_label)

        if n.module_origin:
            origin_label = QLabel(f"Source: {n.module_origin}")
            origin_font = origin_label.font()
            origin_font.setPointSize(8)
            origin_label.setFont(origin_font)
            origin_label.setAccessibleName("Notification source module")
            text_col.addWidget(origin_label)

        if n.has_action():
            action_btn = QPushButton(n.action_label)
            action_btn.setAccessibleName(f"Notification action: {n.action_label}")
            action_btn.setSizePolicy(
                QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed
            )
            action_btn.clicked.connect(self._on_action)
            text_col.addWidget(action_btn)

        layout.addLayout(text_col, stretch=1)

        close_btn = QPushButton("×")
        close_btn.setFixedSize(20, 20)
        close_btn.setFlat(True)
        close_btn.setAccessibleName("Dismiss notification")
        close_btn.setToolTip("Dismiss this notification")
        close_btn.clicked.connect(self._on_dismiss)
        layout.addWidget(close_btn, alignment=Qt.AlignmentFlag.AlignTop)

        self._action_callback = n.action_callback

    def _start_auto_dismiss(self, n: Notification) -> None:
        if n.auto_dismiss_seconds <= 0:
            return
        self._auto_timer = QTimer(self)
        self._auto_timer.setSingleShot(True)
        self._auto_timer.timeout.connect(self._on_dismiss)
        self._auto_timer.start(n.auto_dismiss_seconds * 1000)

    def _on_dismiss(self) -> None:
        if self._auto_timer is not None:
            self._auto_timer.stop()
        self.dismissed.emit(self._notification_id)

    def _on_action(self) -> None:
        if self._action_callback is not None:
            try:
                self._action_callback()
            except Exception as exc:  # noqa: BLE001
                _log.error(
                    "notification_action_failed",
                    notification_id=self._notification_id,
                    error=str(exc),
                )


class NotificationStack(QWidget):
    """Stack of up to ``MAX_VISIBLE`` notification banners.

    Positioned in the bottom-right corner of the parent widget.
    Subscribes to ``NotificationService`` and rebuilds its list whenever
    the service's change callback fires.
    """

    def __init__(
        self,
        notification_service: NotificationService,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self._service = notification_service
        self._banners: dict[str, NotificationBanner] = {}

        self.setAccessibleName("Notification area")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(6)
        layout.setAlignment(Qt.AlignmentFlag.AlignBottom | Qt.AlignmentFlag.AlignRight)
        self._layout = layout

        self.setFixedWidth(360)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint | Qt.WindowType.Tool
        )

        self._service.add_change_listener(self._refresh)
        self._refresh()

    def _refresh(self) -> None:
        active = self._service.list_active()[:MAX_VISIBLE]
        active_ids = {n.notification_id for n in active}

        # Remove banners that are no longer active
        for nid in list(self._banners.keys()):
            if nid not in active_ids:
                banner = self._banners.pop(nid)
                self._layout.removeWidget(banner)
                banner.deleteLater()

        # Add new banners
        for notification in active:
            nid = notification.notification_id
            if nid not in self._banners:
                banner = NotificationBanner(notification, self)
                banner.dismissed.connect(self._on_banner_dismissed)
                self._banners[nid] = banner
                self._layout.addWidget(banner)

        self.setVisible(bool(self._banners))
        self.adjustSize()

    def _on_banner_dismissed(self, notification_id: str) -> None:
        self._service.dismiss(notification_id)
