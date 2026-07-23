from __future__ import annotations

from typing import Any

from PySide6.QtWidgets import (
    QDialog,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QVBoxLayout,
)

from windows_control_center.ui.design.tokens import ControlHeight, FontSize, Spacing
from windows_control_center.ui.widgets.risk_badge import RiskBadge


class ConfirmationDialog(QDialog):
    def __init__(self, parent: Any = None) -> None:
        super().__init__(parent)
        self.setAccessibleName("Confirmation dialog")
        self.setMinimumWidth(400)
        self.setModal(True)

    @staticmethod
    def confirm(
        parent: Any,
        title: str,
        message: str,
        risk_level: str = "moderate",
        confirm_text: str = "Confirm",
    ) -> bool:
        dlg = ConfirmationDialog(parent)
        dlg.setWindowTitle(title)
        layout = QVBoxLayout(dlg)
        layout.setSpacing(Spacing.MD)
        layout.setContentsMargins(Spacing.XL, Spacing.XL, Spacing.XL, Spacing.XL)

        title_lbl = QLabel(title)
        tf = title_lbl.font()
        tf.setPointSize(FontSize.HEADING)
        tf.setBold(True)
        title_lbl.setFont(tf)
        layout.addWidget(title_lbl)

        if risk_level and risk_level != "read_only":
            badge = RiskBadge(risk_level)
            layout.addWidget(badge)

        msg_lbl = QLabel(message)
        msg_lbl.setWordWrap(True)
        msg_lbl.setAccessibleName("Confirmation message")
        mf = msg_lbl.font()
        mf.setPointSize(FontSize.BODY)
        msg_lbl.setFont(mf)
        layout.addWidget(msg_lbl)

        layout.addSpacing(Spacing.MD)

        btn_row = QHBoxLayout()
        btn_row.addStretch()

        cancel_btn = QPushButton("Cancel")
        cancel_btn.setAccessibleName("Cancel action")
        cancel_btn.setFixedHeight(ControlHeight.LG)
        btn_row.addWidget(cancel_btn)

        confirm_btn = QPushButton(confirm_text)
        confirm_btn.setAccessibleName(confirm_text)
        confirm_btn.setFixedHeight(ControlHeight.LG)
        btn_row.addWidget(confirm_btn)

        layout.addLayout(btn_row)

        cancel_btn.clicked.connect(dlg.reject)
        confirm_btn.clicked.connect(dlg.accept)

        return dlg.exec() == QDialog.DialogCode.Accepted
