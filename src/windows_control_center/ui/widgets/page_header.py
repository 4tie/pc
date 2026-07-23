from __future__ import annotations

from PySide6.QtCore import Signal
from PySide6.QtWidgets import QHBoxLayout, QLabel, QPushButton, QVBoxLayout, QWidget

from windows_control_center.ui.design.tokens import FontSize, Spacing


class PageHeader(QWidget):
    refresh_requested = Signal()

    def __init__(
        self,
        title: str,
        subtitle: str = "",
        show_refresh: bool = False,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self.setAccessibleName(f"{title} page header")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(Spacing.XXL, Spacing.XL, Spacing.XXL, Spacing.LG)
        layout.setSpacing(Spacing.XS)

        row = QHBoxLayout()
        row.setSpacing(Spacing.MD)

        title_label = QLabel(title)
        title_label.setAccessibleName("Page title")
        tf = title_label.font()
        tf.setPointSize(FontSize.HEADING)
        tf.setBold(True)
        title_label.setFont(tf)
        row.addWidget(title_label)

        if show_refresh:
            self._refresh_btn = QPushButton("Refresh")
            self._refresh_btn.setAccessibleName("Refresh page data")
            self._refresh_btn.setToolTip("Refresh the data on this page")
            self._refresh_btn.setFixedHeight(28)
            self._refresh_btn.clicked.connect(self.refresh_requested.emit)
            row.addWidget(self._refresh_btn)

        row.addStretch()
        layout.addLayout(row)

        self._last_updated = QLabel()
        self._last_updated.setAccessibleName("Last updated timestamp")
        uf = self._last_updated.font()
        uf.setPointSize(FontSize.CAPTION)
        self._last_updated.setFont(uf)
        layout.addWidget(self._last_updated)

        if subtitle:
            sub = QLabel(subtitle)
            sub.setWordWrap(True)
            sf = sub.font()
            sf.setPointSize(FontSize.BODY)
            sub.setFont(sf)
            layout.addWidget(sub)

    def set_last_updated(self, text: str) -> None:
        self._last_updated.setText(text)
