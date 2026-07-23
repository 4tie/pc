"""AI Assistant module — View for Ollama-powered chat."""

from __future__ import annotations

from typing import Any

import structlog
from PySide6.QtWidgets import (
    QComboBox,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QTextBrowser,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from windows_control_center.modules.ai_assistant.viewmodel import AIAssistantViewModel
from windows_control_center.ui.design.tokens import FontSize, Spacing
from windows_control_center.ui.widgets.page_header import PageHeader

_log: Any = structlog.get_logger(__name__)


class AIAssistantView(QWidget):
    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setAccessibleName("AI Assistant")
        self._vm = AIAssistantViewModel()
        self._build_ui()
        self._initialize()

    def _build_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(Spacing.XXL, Spacing.XL, Spacing.XXL, Spacing.XL)
        layout.setSpacing(Spacing.MD)

        self._header = PageHeader(
            title="AI Assistant",
            subtitle="Chat with a local Ollama model",
            show_refresh=True,
        )
        self._header.refresh_requested.connect(self._on_refresh_models)
        layout.addWidget(self._header)

        model_row = QHBoxLayout()
        model_row.setSpacing(Spacing.SM)

        model_label = QLabel("Model:")
        mf = model_label.font()
        mf.setPointSize(FontSize.BODY)
        model_label.setFont(mf)
        model_row.addWidget(model_label)

        self._model_combo = QComboBox()
        self._model_combo.setAccessibleName("Model selector")
        self._model_combo.setMinimumWidth(200)
        self._model_combo.currentTextChanged.connect(self._on_model_changed)
        model_row.addWidget(self._model_combo, stretch=1)

        self._refresh_models_btn = QPushButton("Refresh")
        self._refresh_models_btn.setAccessibleName("Refresh model list")
        self._refresh_models_btn.clicked.connect(self._on_refresh_models)
        model_row.addWidget(self._refresh_models_btn)

        layout.addLayout(model_row)

        self._chat_display = QTextBrowser()
        self._chat_display.setAccessibleName("Chat history")
        self._chat_display.setOpenExternalLinks(False)
        layout.addWidget(self._chat_display, stretch=1)

        input_row = QHBoxLayout()
        input_row.setSpacing(Spacing.SM)

        self._input = QTextEdit()
        self._input.setAccessibleName("Message input")
        self._input.setPlaceholderText("Type your message...")
        self._input.setMaximumHeight(80)
        self._input.setTabChangesFocus(True)
        input_row.addWidget(self._input, stretch=1)

        btn_col = QVBoxLayout()
        btn_col.setSpacing(Spacing.XS)

        self._send_btn = QPushButton("Send")
        self._send_btn.setAccessibleName("Send message")
        self._send_btn.clicked.connect(self._on_send)
        btn_col.addWidget(self._send_btn)

        self._clear_btn = QPushButton("Clear")
        self._clear_btn.setAccessibleName("Clear chat history")
        self._clear_btn.clicked.connect(self._on_clear)
        btn_col.addWidget(self._clear_btn)

        input_row.addLayout(btn_col)
        layout.addLayout(input_row)

        self._status_label = QLabel()
        self._status_label.setAccessibleName("AI Assistant status")
        sf = self._status_label.font()
        sf.setPointSize(FontSize.CAPTION)
        self._status_label.setFont(sf)
        layout.addWidget(self._status_label)

    def _initialize(self) -> None:
        connected = self._vm.check_ollama()
        if connected:
            self._status_label.setText("Connected to Ollama")
            self._load_models()
        else:
            self._status_label.setText("Cannot connect to Ollama — is it running?")
            self._send_btn.setEnabled(False)

    def _load_models(self) -> None:
        models = self._vm.load_models()
        self._model_combo.clear()
        for m in models:
            self._model_combo.addItem(m.name)
        if models:
            self._status_label.setText(f"Connected — {len(models)} model(s) available")
        else:
            self._status_label.setText("Connected but no models found. Pull a model first.")

    def _on_refresh_models(self) -> None:
        self._initialize()

    def _on_model_changed(self, name: str) -> None:
        self._vm.set_model(name)

    def _on_send(self) -> None:
        text = self._input.toPlainText().strip()
        if not text:
            return
        if self._vm.is_busy:
            self._status_label.setText("Busy — please wait...")
            return
        self._input.clear()
        self._append_message("You", text)
        self._send_btn.setEnabled(False)
        self._status_label.setText("Thinking...")
        response = self._vm.send_message(text)
        self._append_message("Assistant", response)
        self._send_btn.setEnabled(True)
        self._status_label.setText("Ready")

    def _on_clear(self) -> None:
        self._vm.clear_history()
        self._chat_display.clear()
        self._status_label.setText("Chat cleared")

    def _append_message(self, role: str, content: str) -> None:
        escaped = content.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        html = (
            f'<div style="margin-bottom:8px;">'
            f'<b>{role}:</b><br>'
            f'<span style="color:#ccc;">{escaped.replace(chr(10), "<br>")}</span>'
            f'</div>'
        )
        self._chat_display.append(html)
        sb = self._chat_display.verticalScrollBar()
        if sb is not None:
            sb.setValue(sb.maximum())
