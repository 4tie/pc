"""Placeholder view for modules scheduled for a future implementation phase.

Displayed when the user navigates to a module whose availability is PLANNED.
The view clearly communicates that the feature is not yet available without
presenting any fake controls or fake data.
"""

from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QLabel, QVBoxLayout, QWidget

from windows_control_center.modules.registry import ModuleDescriptor


class PlannedModuleView(QWidget):
    """Unavailable-module placeholder view.

    Shows the module name, a clear "not yet implemented" message, and the
    phase in which the module will be delivered.  Contains no action buttons
    and no placeholder metrics.
    """

    def __init__(self, descriptor: ModuleDescriptor, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setAccessibleName(f"{descriptor.display_name} — not yet available")
        self._build_ui(descriptor)

    def _build_ui(self, descriptor: ModuleDescriptor) -> None:
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.setSpacing(12)
        layout.setContentsMargins(40, 40, 40, 40)

        name_label = QLabel(descriptor.display_name)
        name_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        name_font = name_label.font()
        name_font.setPointSize(18)
        name_font.setBold(True)
        name_label.setFont(name_font)
        name_label.setAccessibleName("Module name")

        scheduled_label = QLabel("Scheduled for a later implementation phase")
        scheduled_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        scheduled_font = scheduled_label.font()
        scheduled_font.setPointSize(11)
        scheduled_label.setFont(scheduled_font)
        scheduled_label.setAccessibleName("Availability status")

        phase_text = (
            f"Required phase: {descriptor.required_phase}"
            if descriptor.required_phase is not None
            else ""
        )
        phase_label = QLabel(phase_text)
        phase_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        phase_label.setVisible(bool(phase_text))
        phase_label.setAccessibleName("Required implementation phase")

        reason_label = QLabel(descriptor.unavailability_reason)
        reason_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        reason_label.setWordWrap(True)
        reason_label.setVisible(bool(descriptor.unavailability_reason))
        reason_label.setAccessibleName("Unavailability reason")

        layout.addStretch()
        layout.addWidget(name_label)
        layout.addWidget(scheduled_label)
        if phase_text:
            layout.addWidget(phase_label)
        if descriptor.unavailability_reason:
            layout.addWidget(reason_label)
        layout.addStretch()
