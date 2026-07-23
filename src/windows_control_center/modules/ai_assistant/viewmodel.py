"""AI Assistant module — ViewModel for Ollama-powered chat."""

from __future__ import annotations

from typing import Any

import structlog

from windows_control_center.core.services.ollama_service import OllamaService
from windows_control_center.domain.models.system import ChatMessage, OllamaModel

_log: Any = structlog.get_logger(__name__)


class AIAssistantViewModel:
    def __init__(self, service: OllamaService | None = None) -> None:
        self._service = service or OllamaService()
        self._models: list[OllamaModel] = []
        self._current_model: str = ""
        self._is_connected: bool = False
        self._is_busy: bool = False

    @property
    def messages(self) -> list[ChatMessage]:
        return self._service.session.messages

    @property
    def current_model(self) -> str:
        return self._current_model

    @property
    def is_connected(self) -> bool:
        return self._is_connected

    @property
    def is_busy(self) -> bool:
        return self._is_busy

    def check_ollama(self) -> bool:
        result = self._service.check_connection()
        self._is_connected = result.succeeded
        return self._is_connected

    def load_models(self) -> list[OllamaModel]:
        self._models = self._service.list_models()
        if self._models and not self._current_model:
            self._current_model = self._models[0].name
        return list(self._models)

    def set_model(self, name: str) -> None:
        self._current_model = name

    def send_message(self, text: str) -> str:
        if not text.strip():
            return ""
        if not self._current_model:
            return "No model selected."
        self._is_busy = True
        try:
            _log.info("ai_message_sent", model=self._current_model, length=len(text))
            response = self._service.send_message(self._current_model, text)
            _log.info("ai_response_received", length=len(response))
            return response
        finally:
            self._is_busy = False

    def clear_history(self) -> None:
        self._service.session.clear()
        _log.info("ai_history_cleared")
