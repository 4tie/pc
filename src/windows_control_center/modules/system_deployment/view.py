"""System deployment module — View for system preparation actions."""

from __future__ import annotations

from typing import Any

import structlog
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)

from windows_control_center.domain.models.deployment import (
    DeploymentAction,
    DeploymentActionResult,
    DeploymentStatus,
)
from windows_control_center.modules.system_deployment.viewmodel import SystemDeploymentViewModel
from windows_control_center.ui.design.tokens import ControlHeight, FontSize, Spacing
from windows_control_center.ui.widgets.confirmation_dialog import ConfirmationDialog
from windows_control_center.ui.widgets.page_header import PageHeader
from windows_control_center.ui.widgets.progress_display import ProgressDisplay
from windows_control_center.ui.widgets.risk_badge import RiskBadge

_log: Any = structlog.get_logger(__name__)


class ActionCard(QWidget):
    """Card widget for a single deployment action."""

    def __init__(
        self,
        action: DeploymentAction,
        env_input: QLineEdit | None = None,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self._action = action
        self._env_input = env_input
        self._result: DeploymentActionResult | None = None
        self._build_ui()

    def _build_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(Spacing.LG, Spacing.LG, Spacing.LG, Spacing.LG)
        layout.setSpacing(Spacing.MD)

        # Header row
        header_row = QHBoxLayout()
        header_row.setSpacing(Spacing.SM)

        title = QLabel(self._action.name)
        title.setAccessibleName(f"Action title: {self._action.id}")
        tf = title.font()
        tf.setPointSize(FontSize.SUBHEADING)
        tf.setBold(True)
        title.setFont(tf)
        header_row.addWidget(title, stretch=1)

        risk_badge = RiskBadge(self._action.risk_level.value)
        header_row.addWidget(risk_badge)

        layout.addLayout(header_row)

        # Category label
        category = QLabel(self._action.category)
        category.setAccessibleName(f"Action category: {self._action.category}")
        cf = category.font()
        cf.setPointSize(FontSize.CAPTION)
        category.setFont(cf)
        layout.addWidget(category)

        # Description
        desc = QLabel(self._action.description)
        desc.setAccessibleName(f"Action description: {self._action.id}")
        desc.setWordWrap(True)
        df = desc.font()
        df.setPointSize(FontSize.BODY)
        desc.setFont(df)
        layout.addWidget(desc)

        # Estimated duration
        duration = QLabel(f"Estimated time: {self._action.estimated_duration}")
        duration.setAccessibleName(f"Action duration: {self._action.id}")
        ef = duration.font()
        ef.setPointSize(FontSize.CAPTION)
        duration.setFont(ef)
        layout.addWidget(duration)

        # Progress display (hidden by default)
        self._progress = ProgressDisplay()
        self._progress.setVisible(False)
        layout.addWidget(self._progress)

        # Status label
        self._status_label = QLabel("Ready")
        self._status_label.setAccessibleName(f"Action status: {self._action.id}")
        sf = self._status_label.font()
        sf.setPointSize(FontSize.CAPTION)
        self._status_label.setFont(sf)
        layout.addWidget(self._status_label)

        # Execute button
        self._execute_btn = QPushButton("Execute")
        self._execute_btn.setAccessibleName(f"Execute action: {self._action.id}")
        self._execute_btn.setFixedHeight(ControlHeight.LG)
        layout.addWidget(self._execute_btn)

        # Result message (hidden by default)
        self._result_label = QLabel()
        self._result_label.setAccessibleName(f"Action result: {self._action.id}")
        self._result_label.setWordWrap(True)
        self._result_label.setVisible(False)
        rf = self._result_label.font()
        rf.setPointSize(FontSize.BODY)
        self._result_label.setFont(rf)
        layout.addWidget(self._result_label)

    def set_running(self, running: bool) -> None:
        """Set the running state of the action."""
        self._execute_btn.setEnabled(not running)
        if running:
            self._progress.setVisible(True)
            self._progress.set_progress(0)
            self._status_label.setText("Running...")
        else:
            self._progress.setVisible(False)

    def set_progress(self, percent: int, message: str) -> None:
        """Update progress display."""
        self._progress.set_progress(percent)
        self._progress.set_label(message)

    def set_result(self, result: DeploymentActionResult) -> None:
        """Set the result of the action."""
        self._result = result
        self._progress.setVisible(False)

        if result.status == DeploymentStatus.COMPLETED:
            self._status_label.setText("Completed")
            self._status_label.setStyleSheet("color: green;")
            self._result_label.setText(result.message)
            self._result_label.setStyleSheet("color: green;")
        elif result.status == DeploymentStatus.FAILED:
            self._status_label.setText("Failed")
            self._status_label.setStyleSheet("color: red;")
            self._result_label.setText(f"{result.message}\n\nDetails: {result.technical_details}")
            self._result_label.setStyleSheet("color: red;")

        self._result_label.setVisible(True)

    def get_execute_button(self) -> QPushButton:
        """Get the execute button for signal connection."""
        return self._execute_btn

    def get_environment_name(self) -> str:
        """Get the environment name from the input field."""
        if self._env_input:
            return self._env_input.text().strip() or "Dev"
        return "Dev"


class SystemDeploymentView(QWidget):
    """View for system deployment actions."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setAccessibleName("System Deployment")
        self._vm = SystemDeploymentViewModel()
        self._cards: dict[str, ActionCard] = {}
        self._build_ui()
        self._connect_signals()
        self._load_actions()

    def _build_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(Spacing.XXL, Spacing.XL, Spacing.XXL, Spacing.XL)
        layout.setSpacing(Spacing.MD)

        self._header = PageHeader(
            title="System Deployment",
            subtitle=(
                "Prepare your Windows system for development by "
                "removing bloatware and optimizing settings"
            ),
            show_refresh=True,
        )
        self._header.refresh_requested.connect(self._refresh)
        layout.addWidget(self._header)

        # Action buttons row
        btn_row = QHBoxLayout()
        btn_row.setSpacing(Spacing.SM)

        # Environment name input for coding environment
        env_label = QLabel("Environment Name:")
        env_label.setAccessibleName("Environment name label")
        elf = env_label.font()
        elf.setPointSize(FontSize.BODY)
        env_label.setFont(elf)
        btn_row.addWidget(env_label)

        self._env_name_input = QLineEdit("Dev")
        self._env_name_input.setAccessibleName("Environment name input")
        self._env_name_input.setFixedWidth(150)
        btn_row.addWidget(self._env_name_input)

        self._run_all_btn = QPushButton("Run All Actions")
        self._run_all_btn.setAccessibleName("Run all deployment actions")
        self._run_all_btn.setFixedHeight(ControlHeight.LG)
        self._run_all_btn.clicked.connect(self._on_run_all)
        btn_row.addWidget(self._run_all_btn)

        btn_row.addStretch()
        layout.addLayout(btn_row)

        # Scroll area for action cards
        scroll = QScrollArea()
        scroll.setAccessibleName("Deployment actions scroll area")
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)

        self._cards_container = QWidget()
        self._cards_layout = QGridLayout(self._cards_container)
        self._cards_layout.setSpacing(Spacing.MD)
        self._cards_layout.setAlignment(Qt.AlignmentFlag.AlignTop)

        scroll.setWidget(self._cards_container)
        layout.addWidget(scroll, stretch=1)

    def _connect_signals(self) -> None:
        """Connect ViewModel signals to UI updates."""
        self._vm.actions_loaded.connect(self._on_actions_loaded)
        self._vm.action_started.connect(self._on_action_started)
        self._vm.action_progress.connect(self._on_action_progress)
        self._vm.action_completed.connect(self._on_action_completed)
        self._vm.action_failed.connect(self._on_action_failed)

    def _load_actions(self) -> None:
        """Load deployment actions from ViewModel."""
        self._vm.load_actions()

    def _refresh(self) -> None:
        """Refresh actions and results."""
        self._vm.refresh()

    def _on_actions_loaded(self, actions: list[DeploymentAction]) -> None:
        """Handle actions loaded signal."""
        # Clear existing cards
        for i in reversed(range(self._cards_layout.count())):
            item = self._cards_layout.takeAt(i)
            if item is not None:
                widget = item.widget()
                if widget is not None:
                    widget.deleteLater()
        self._cards.clear()

        # Create new cards
        for i, action in enumerate(actions):
            card = ActionCard(action, env_input=self._env_name_input)
            card.get_execute_button().clicked.connect(
                lambda checked, a=action, c=card: self._on_execute_action(a, c)
            )
            self._cards[action.id] = card
            # Two columns grid
            row = i // 2
            col = i % 2
            self._cards_layout.addWidget(card, row, col)

    def _on_execute_action(
        self, action: DeploymentAction, card: ActionCard
    ) -> None:
        """Handle execute button click for a single action."""
        environment_name = card.get_environment_name()

        # For coding environment, show the custom name in the message
        if action.id == "setup_coding_environment":
            message = (
                f"{action.description}\n\n"
                f"Environment Name: {environment_name}\n"
                f"Directory: C:\\{environment_name}\n\n"
                f"Risk Level: {action.risk_level.display_label}\n\n"
                f"Are you sure you want to proceed?"
            )
        else:
            message = (
                f"{action.description}\n\n"
                f"Risk Level: {action.risk_level.display_label}\n\n"
                f"Are you sure you want to proceed?"
            )

        confirmed = ConfirmationDialog.confirm(
            self,
            title=f"Execute: {action.name}",
            message=message,
            risk_level=action.risk_level.value,
            confirm_text="Execute",
        )
        if confirmed:
            self._vm.execute_action(action.id, environment_name)

    def _on_run_all(self) -> None:
        """Handle run all button click."""
        environment_name = self._env_name_input.text().strip() or "Dev"

        confirmed = ConfirmationDialog.confirm(
            self,
            title="Run All Actions",
            message=(
                "This will execute all 6 deployment actions in sequence:\n\n"
                "1. Remove Pre-Installed Bloatware\n"
                "2. Disable Telemetry and Data Collection\n"
                "3. Disable Background Services\n"
                "4. Remove OneDrive\n"
                "5. Block Windows Update\n"
                f"6. Setup Coding Environment ({environment_name})\n\n"
                "Some actions are HIGH risk. Are you sure you want to proceed?"
            ),
            risk_level="high",
            confirm_text="Run All",
        )
        if confirmed:
            self._vm.execute_all()

    def _on_action_started(self, action_id: str) -> None:
        """Handle action started signal."""
        if action_id in self._cards:
            self._cards[action_id].set_running(True)

    def _on_action_progress(self, action_id: str, percent: int, message: str) -> None:
        """Handle action progress signal."""
        if action_id in self._cards:
            self._cards[action_id].set_progress(percent, message)

    def _on_action_completed(self, action_id: str, result: DeploymentActionResult) -> None:
        """Handle action completed signal."""
        if action_id in self._cards:
            self._cards[action_id].set_running(False)
            self._cards[action_id].set_result(result)

    def _on_action_failed(self, action_id: str, error: Exception) -> None:
        """Handle action failed signal."""
        if action_id in self._cards:
            self._cards[action_id].set_running(False)
            self._cards[action_id].set_result(
                DeploymentActionResult(
                    action_id=action_id,
                    status=DeploymentStatus.FAILED,
                    message=f"Execution failed: {str(error)}",
                    technical_details=str(error),
                )
            )
