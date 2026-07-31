"""Navigation sidebar widget for Windows Control Center.

``NavigationSidebar`` renders the left navigation panel populated from the
``NavigationController``.  It supports:

- Expanded mode (icon + label) and collapsed mode (icon only)
- Keyboard navigation (up/down arrow, Enter)
- Tooltips in collapsed mode
- Persistence of collapsed state via ``AppState``
- Emitting ``module_selected`` when the user navigates to a module
"""

from __future__ import annotations

from typing import Any

import structlog
from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QLabel,
    QPushButton,
    QScrollArea,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)

from windows_control_center.modules.registry import ModuleDescriptor
from windows_control_center.ui.navigation.controller import NavigationController

_log: Any = structlog.get_logger(__name__)

_EXPANDED_WIDTH = 200
_COLLAPSED_WIDTH = 56


class _NavItemButton(QPushButton):
    """A single navigation entry button."""

    def __init__(
        self,
        descriptor: ModuleDescriptor,
        collapsed: bool,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self._descriptor = descriptor
        self.setCheckable(True)
        self.setFlat(True)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.setFixedHeight(40)
        self.setAccessibleName(descriptor.display_name)
        self.update_display(collapsed)

    @property
    def module_id(self) -> str:
        """The module ID this button represents."""
        return self._descriptor.module_id

    def update_display(self, collapsed: bool) -> None:
        """Switch between expanded (icon + label) and collapsed (icon) display."""
        icon = self._descriptor.icon_ref or "○"
        if collapsed:
            self.setText(icon)
            self.setToolTip(self._descriptor.display_name)
        else:
            self.setText(f"  {icon}  {self._descriptor.display_name}")
            self.setToolTip("")
        self.setStyleSheet(self._style(collapsed))

    @staticmethod
    def _style(collapsed: bool) -> str:
        align = "center" if collapsed else "left"
        return (
            f"QPushButton {{ text-align: {align}; padding: 8px 10px; margin: 2px 4px; "
            f"border: 1px solid transparent; border-radius: 8px; }}"
            "QPushButton:checked { background-color: rgba(76, 163, 228, 0.22); "
            "color: palette(link); border-color: palette(link); }"
            "QPushButton:hover:!checked { background-color: palette(alternateBase); "
            "border-color: palette(midlight); }"
        )


class NavigationSidebar(QWidget):
    """Left navigation sidebar driven by the ``NavigationController``.

    Emits ``module_selected(module_id)`` when the user activates a module.
    The main window connects this signal to the navigation controller's
    ``navigate_to`` method and to the stacked widget's page switcher.
    """

    module_selected = Signal(str)

    def __init__(
        self,
        controller: NavigationController,
        collapsed: bool = False,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self._controller = controller
        self._collapsed = collapsed
        self._buttons: list[_NavItemButton] = []

        self.setAccessibleName("Navigation sidebar")
        self._build_ui()
        self._set_width()

    # ------------------------------------------------------------------
    # Public interface
    # ------------------------------------------------------------------

    def select_module(self, module_id: str) -> None:
        """Highlight the nav button for ``module_id`` without emitting a signal."""
        for btn in self._buttons:
            btn.setChecked(btn.module_id == module_id)

    def set_collapsed(self, collapsed: bool) -> None:
        """Expand or collapse the sidebar."""
        self._collapsed = collapsed
        for btn in self._buttons:
            btn.update_display(collapsed)
        self._toggle_btn.setText("▶" if collapsed else "◀")
        self._set_width()

    @property
    def is_collapsed(self) -> bool:
        """Return True if the sidebar is currently collapsed."""
        return self._collapsed

    # ------------------------------------------------------------------
    # UI construction
    # ------------------------------------------------------------------

    def _build_ui(self) -> None:
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)

        # Scrollable nav area
        self._scroll = QScrollArea()
        self._scroll.setWidgetResizable(True)
        self._scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self._scroll.setFrameShape(self._scroll.Shape.NoFrame)
        self._scroll.setStyleSheet("QScrollArea { background: transparent; }")
        outer.addWidget(self._scroll, stretch=1)

        self._nav_container = QWidget()
        self._nav_container.setAutoFillBackground(True)
        self._nav_container.setStyleSheet(
            "background-color: palette(alternateBase); "
            "border: 1px solid palette(mid); "
            "border-radius: 12px;"
        )
        self._nav_layout = QVBoxLayout(self._nav_container)
        self._nav_layout.setContentsMargins(4, 8, 4, 8)
        self._nav_layout.setSpacing(2)
        self._nav_layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        self._scroll.setWidget(self._nav_container)

        self._populate_nav()

        # Toggle collapse button at bottom
        self._toggle_btn = QPushButton("◀" if not self._collapsed else "▶")
        self._toggle_btn.setFlat(True)
        self._toggle_btn.setFixedHeight(32)
        self._toggle_btn.setStyleSheet(
            "QPushButton { "
            "border: 1px solid palette(mid); "
            "border-radius: 8px; "
            "margin: 6px; "
            "background-color: transparent; }"
            "QPushButton:hover { "
            "background-color: palette(alternateBase); "
            "border-color: palette(highlight); }"
        )
        self._toggle_btn.setAccessibleName("Toggle sidebar collapse")
        self._toggle_btn.setToolTip("Collapse / expand the navigation panel")
        self._toggle_btn.clicked.connect(self._on_toggle)
        outer.addWidget(self._toggle_btn)

    def _populate_nav(self) -> None:
        """Create nav buttons from the controller's module list."""
        current_group: str | None = None

        for descriptor in self._controller.all_descriptors():
            # Group separator label
            if descriptor.nav_group != current_group:
                current_group = descriptor.nav_group
                if not self._collapsed and current_group != "main":
                    sep = QLabel(current_group.upper())
                    sep_font = sep.font()
                    sep_font.setPointSize(7)
                    sep.setFont(sep_font)
                    sep.setContentsMargins(8, 12, 8, 2)
                    sep.setAccessibleName(f"Navigation group: {current_group}")
                    self._nav_layout.addWidget(sep)

            btn = _NavItemButton(descriptor, self._collapsed, self._nav_container)
            btn.clicked.connect(  # noqa: E501
                lambda checked, mid=descriptor.module_id: self._on_module_clicked(mid)
            )
            self._buttons.append(btn)
            self._nav_layout.addWidget(btn)

        self._nav_layout.addStretch()

        # Pre-select the active module
        self.select_module(self._controller.active_module_id)

    def _set_width(self) -> None:
        width = _COLLAPSED_WIDTH if self._collapsed else _EXPANDED_WIDTH
        self.setFixedWidth(width)

    # ------------------------------------------------------------------
    # Slots
    # ------------------------------------------------------------------

    def _on_module_clicked(self, module_id: str) -> None:
        _log.debug("navigation_sidebar_clicked", module_id=module_id)
        self.select_module(module_id)
        self.module_selected.emit(module_id)

    def _on_toggle(self) -> None:
        new_collapsed = not self._collapsed
        self.set_collapsed(new_collapsed)
        _log.debug("sidebar_toggled", collapsed=new_collapsed)
        # Emit with a sentinel so the main window can persist the state
        self.module_selected.emit("")  # empty string = no navigation, only state change

    # ------------------------------------------------------------------
    # Keyboard navigation
    # ------------------------------------------------------------------

    def keyPressEvent(self, event: Any) -> None:  # noqa: N802
        """Handle up/down arrow navigation and Enter to select."""

        key = event.key()
        checked_idx = next(
            (i for i, b in enumerate(self._buttons) if b.isChecked()), 0
        )

        if key == Qt.Key.Key_Down:
            new_idx = min(checked_idx + 1, len(self._buttons) - 1)
            self._buttons[new_idx].setFocus()
        elif key == Qt.Key.Key_Up:
            new_idx = max(checked_idx - 1, 0)
            self._buttons[new_idx].setFocus()
        elif key in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
            focused = self.focusWidget()
            for btn in self._buttons:
                if btn is focused:
                    self._on_module_clicked(btn.module_id)
                    break
        else:
            super().keyPressEvent(event)
