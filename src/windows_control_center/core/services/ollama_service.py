"""Ollama service — local AI inference via Ollama HTTP API."""

from __future__ import annotations

import json
import urllib.error
import urllib.request
from datetime import UTC, datetime
from typing import Any, cast

import structlog

from windows_control_center.core.operations.model import (
    OperationResult,
    OperationStatus,
)
from windows_control_center.domain.models.system import ChatMessage, OllamaModel

_log: Any = structlog.get_logger(__name__)

_DEFAULT_BASE_URL = "http://127.0.0.1:11434"
_DEFAULT_TIMEOUT_S = 30
_CHAT_TIMEOUT_S = 120


class ChatSession:
    def __init__(self, max_messages: int = 100) -> None:
        self._messages: list[ChatMessage] = []
        self._max_messages = max_messages

    @property
    def messages(self) -> list[ChatMessage]:
        return list(self._messages)

    def add_user_message(self, content: str) -> ChatMessage:
        msg = ChatMessage(
            role="user",
            content=content,
            timestamp=datetime.now(UTC).isoformat(),
        )
        self._messages.append(msg)
        self._trim()
        return msg

    def add_assistant_message(self, content: str) -> ChatMessage:
        msg = ChatMessage(
            role="assistant",
            content=content,
            timestamp=datetime.now(UTC).isoformat(),
        )
        self._messages.append(msg)
        self._trim()
        return msg

    def clear(self) -> None:
        self._messages.clear()

    def to_api_messages(self) -> list[dict[str, str]]:
        return [{"role": m.role, "content": m.content} for m in self._messages]

    def _trim(self) -> None:
        if len(self._messages) > self._max_messages:
            self._messages = self._messages[-self._max_messages:]


class OllamaService:
    def __init__(self, base_url: str | None = None) -> None:
        self._base_url = (base_url or _DEFAULT_BASE_URL).rstrip("/")
        self._session = ChatSession()

    @property
    def session(self) -> ChatSession:
        return self._session

    def check_connection(self) -> OperationResult:
        try:
            resp = self._request("GET", "/api/tags", timeout_s=_DEFAULT_TIMEOUT_S)
            if resp is not None:
                return OperationResult(
                    operation_id="",
                    operation_name="check_ollama",
                    status=OperationStatus.SUCCEEDED,
                    message="Ollama is running",
                )
        except OSError as exc:
            _log.warning("ollama_connection_failed", error=str(exc))
        return OperationResult(
            operation_id="",
            operation_name="check_ollama",
            status=OperationStatus.FAILED,
            message="Cannot connect to Ollama. Is it running?",
            error_title="Ollama Not Running",
            error_explanation=(
                "The Ollama server was not found at "
                f"{self._base_url}. Start Ollama and try again."
            ),
            technical_details="Install Ollama from https://ollama.com",
        )

    def list_models(self) -> list[OllamaModel]:
        try:
            resp = self._request("GET", "/api/tags", timeout_s=_DEFAULT_TIMEOUT_S)
            if resp is None:
                return []
            models = resp.get("models", [])
            result: list[OllamaModel] = []
            for m in models:
                details = m.get("details", {})
                result.append(OllamaModel(
                    name=m.get("name", ""),
                    size=m.get("size", 0),
                    modified_at=m.get("modified_at", ""),
                    family=details.get("family", ""),
                    parameter_size=details.get("parameter_size", ""),
                    quantization=details.get("quantization_level", ""),
                ))
            return result
        except (OSError, ValueError) as exc:
            _log.error("ollama_list_models_failed", error=str(exc))
            return []

    def send_message(self, model: str, content: str) -> str:
        self._session.add_user_message(content)
        messages = self._session.to_api_messages()
        payload = json.dumps({
            "model": model,
            "messages": messages,
            "stream": False,
        }).encode("utf-8")
        try:
            resp = self._request(
                "POST", "/api/chat", data=payload, timeout_s=_CHAT_TIMEOUT_S,
            )
            if resp is None:
                error_msg = "No response from Ollama."
                self._session.add_assistant_message(error_msg)
                return error_msg
            message = resp.get("message", {})
            text: str = message.get("content", "")
            self._session.add_assistant_message(text)
            return text
        except (OSError, ValueError) as exc:
            _log.error("ollama_send_failed", error=str(exc))
            error_msg = f"Error: {exc}"
            self._session.add_assistant_message(error_msg)
            return error_msg

    def pull_model(self, model: str) -> OperationResult:
        payload = json.dumps({"name": model, "stream": False}).encode("utf-8")
        try:
            resp = self._request(
                "POST", "/api/pull", data=payload, timeout_s=300,
            )
            if resp is not None:
                return OperationResult(
                    operation_id="",
                    operation_name="pull_model",
                    status=OperationStatus.SUCCEEDED,
                    message=f"Model '{model}' is ready",
                )
        except (OSError, ValueError) as exc:
            _log.error("ollama_pull_failed", model=model, error=str(exc))
            return OperationResult(
                operation_id="",
                operation_name="pull_model",
                status=OperationStatus.FAILED,
                message=f"Failed to pull model '{model}': {exc}",
            )
        return OperationResult(
            operation_id="",
            operation_name="pull_model",
            status=OperationStatus.FAILED,
            message=f"Failed to pull model '{model}'",
        )

    def _request(
        self,
        method: str,
        path: str,
        data: bytes | None = None,
        timeout_s: int = _DEFAULT_TIMEOUT_S,
    ) -> dict[str, Any] | None:
        url = f"{self._base_url}{path}"
        req = urllib.request.Request(
            url,
            data=data,
            method=method,
            headers={"Content-Type": "application/json"} if data else {},
        )
        try:
            with urllib.request.urlopen(req, timeout=timeout_s) as resp:
                body = resp.read().decode("utf-8")
                if body:
                    return cast("dict[str, Any]", json.loads(body))
                return {}
        except urllib.error.URLError:
            return None
        except json.JSONDecodeError:
            return {}
