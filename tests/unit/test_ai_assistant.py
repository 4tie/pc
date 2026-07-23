"""Unit tests for AI Assistant module."""

from __future__ import annotations

import json
from unittest.mock import MagicMock, patch

import pytest

from windows_control_center.core.services.ollama_service import ChatSession, OllamaService
from windows_control_center.domain.models.system import OllamaModel
from windows_control_center.modules.ai_assistant.viewmodel import AIAssistantViewModel


def _mock_response(data: dict | None, status: int = 200) -> MagicMock:
    mock = MagicMock()
    if data is not None:
        mock.read.return_value = json.dumps(data).encode("utf-8")
    else:
        mock.read.side_effect = Exception("connection refused")
    mock.__enter__ = MagicMock(return_value=mock)
    mock.__exit__ = MagicMock(return_value=False)
    return mock


@pytest.mark.unit
class TestChatSession:
    def test_add_user_message(self) -> None:
        session = ChatSession()
        msg = session.add_user_message("Hello")
        assert msg.role == "user"
        assert msg.content == "Hello"
        assert msg.timestamp

    def test_add_assistant_message(self) -> None:
        session = ChatSession()
        msg = session.add_assistant_message("Hi there")
        assert msg.role == "assistant"
        assert msg.content == "Hi there"

    def test_messages_property(self) -> None:
        session = ChatSession()
        session.add_user_message("Q1")
        session.add_assistant_message("A1")
        assert len(session.messages) == 2

    def test_to_api_messages(self) -> None:
        session = ChatSession()
        session.add_user_message("Hi")
        api = session.to_api_messages()
        assert api == [{"role": "user", "content": "Hi"}]

    def test_clear(self) -> None:
        session = ChatSession()
        session.add_user_message("Hi")
        session.clear()
        assert len(session.messages) == 0

    def test_trim(self) -> None:
        session = ChatSession(max_messages=3)
        for i in range(5):
            session.add_user_message(f"msg{i}")
        assert len(session.messages) == 3
        assert session.messages[0].content == "msg2"


@pytest.mark.unit
class TestOllamaService:
    def test_check_connection_success(self) -> None:
        svc = OllamaService()
        with patch("urllib.request.urlopen") as mock_urlopen:
            mock_urlopen.return_value = _mock_response({"models": []})
            result = svc.check_connection()
            assert result.succeeded

    def test_check_connection_failure(self) -> None:
        svc = OllamaService()
        with patch("urllib.request.urlopen") as mock_urlopen:
            mock_urlopen.side_effect = OSError("connection refused")
            result = svc.check_connection()
            assert result.failed

    def test_list_models(self) -> None:
        svc = OllamaService()
        with patch("urllib.request.urlopen") as mock_urlopen:
            mock_urlopen.return_value = _mock_response({
                "models": [{
                    "name": "llama3",
                    "size": 4000000000,
                    "modified_at": "2024-01-01",
                    "details": {
                        "family": "llama",
                        "parameter_size": "8B",
                        "quantization_level": "Q4_0",
                    },
                }]
            })
            models = svc.list_models()
            assert len(models) == 1
            assert models[0].name == "llama3"
            assert models[0].family == "llama"

    def test_list_models_empty(self) -> None:
        svc = OllamaService()
        with patch("urllib.request.urlopen") as mock_urlopen:
            mock_urlopen.return_value = _mock_response({"models": []})
            models = svc.list_models()
            assert len(models) == 0

    def test_list_models_error(self) -> None:
        svc = OllamaService()
        with patch("urllib.request.urlopen") as mock_urlopen:
            mock_urlopen.side_effect = OSError("error")
            models = svc.list_models()
            assert models == []

    def test_send_message(self) -> None:
        svc = OllamaService()
        with patch("urllib.request.urlopen") as mock_urlopen:
            mock_urlopen.return_value = _mock_response({
                "message": {"role": "assistant", "content": "Hello!"},
            })
            response = svc.send_message("llama3", "Hi")
            assert response == "Hello!"
            assert len(svc.session.messages) == 2

    def test_send_message_no_response(self) -> None:
        svc = OllamaService()
        with patch("urllib.request.urlopen") as mock_urlopen:
            mock_urlopen.side_effect = OSError("timeout")
            response = svc.send_message("llama3", "Hi")
            assert "Error" in response

    def test_pull_model_success(self) -> None:
        svc = OllamaService()
        with patch("urllib.request.urlopen") as mock_urlopen:
            mock_urlopen.return_value = _mock_response({"status": "success"})
            result = svc.pull_model("llama3")
            assert result.succeeded

    def test_pull_model_failure(self) -> None:
        svc = OllamaService()
        with patch("urllib.request.urlopen") as mock_urlopen:
            mock_urlopen.side_effect = OSError("pull failed")
            result = svc.pull_model("llama3")
            assert result.failed


@pytest.mark.unit
class TestAIAssistantViewModel:
    def test_check_ollama(self) -> None:
        vm = AIAssistantViewModel()
        with patch.object(vm._service, "check_connection") as mock_check:
            mock_check.return_value = MagicMock(succeeded=True)
            assert vm.check_ollama() is True
            assert vm.is_connected is True

    def test_load_models(self) -> None:
        vm = AIAssistantViewModel()
        with patch.object(vm._service, "list_models") as mock_list:
            mock_list.return_value = [
                OllamaModel("llama3", 4000, "2024", "llama", "8B", "Q4_0"),
            ]
            models = vm.load_models()
            assert len(models) == 1
            assert vm.current_model == "llama3"

    def test_set_model(self) -> None:
        vm = AIAssistantViewModel()
        vm.set_model("gemma")
        assert vm.current_model == "gemma"

    def test_send_message(self) -> None:
        vm = AIAssistantViewModel()
        vm.set_model("llama3")
        with patch.object(vm._service, "send_message") as mock_send:
            mock_send.return_value = "Response"
            result = vm.send_message("Hello")
            assert result == "Response"
            assert vm.is_busy is False

    def test_send_message_empty(self) -> None:
        vm = AIAssistantViewModel()
        result = vm.send_message("  ")
        assert result == ""

    def test_send_message_no_model(self) -> None:
        vm = AIAssistantViewModel()
        result = vm.send_message("Hello")
        assert result == "No model selected."

    def test_clear_history(self) -> None:
        vm = AIAssistantViewModel()
        vm._service.session.add_user_message("Hello")
        vm._service.session.add_assistant_message("Hi")
        assert len(vm.messages) == 2
        vm.clear_history()
        assert len(vm.messages) == 0

    def test_messages_property(self) -> None:
        vm = AIAssistantViewModel()
        assert isinstance(vm.messages, list)

    def test_is_busy_resets(self) -> None:
        vm = AIAssistantViewModel()
        vm.set_model("llama3")
        with patch.object(vm._service, "send_message") as mock_send:
            mock_send.return_value = "ok"
            vm.send_message("test")
            assert vm.is_busy is False
