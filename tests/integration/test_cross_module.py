"""Integration tests — cross-module scenarios exercising real service logic."""

from __future__ import annotations

import os
import tempfile

import pytest

from windows_control_center.core.services.cleanup_service import CleanupService
from windows_control_center.core.services.ollama_service import ChatSession
from windows_control_center.domain.models.system import (
    ChatMessage,
    CleanupTarget,
    OllamaModel,
)


@pytest.mark.integration
class TestCleanupServiceIntegration:
    def test_scan_and_clean_temp_files(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            fpath = os.path.join(tmpdir, "integration_test.txt")
            with open(fpath, "w") as f:
                f.write("integration test data")
            assert os.path.exists(fpath)

            svc = CleanupService()
            target = CleanupTarget(
                name="Integration test",
                path=fpath,
                size_bytes=os.path.getsize(fpath),
                category="temp",
                selected=True,
            )
            result = svc.clean_target(target)
            assert result.succeeded
            assert not os.path.exists(fpath)

    def test_scan_returns_domain_models(self) -> None:
        svc = CleanupService()
        targets = svc.scan_targets()
        assert isinstance(targets, list)
        for t in targets:
            assert isinstance(t, CleanupTarget)
            assert isinstance(t.name, str)
            assert isinstance(t.path, str)
            assert isinstance(t.size_bytes, int)


@pytest.mark.integration
class TestChatSessionIntegration:
    def test_multi_turn_conversation(self) -> None:
        session = ChatSession(max_messages=6)
        turns = [
            ("user", "What is 2+2?"),
            ("assistant", "4"),
            ("user", "And 3+3?"),
            ("assistant", "6"),
            ("user", "Thanks!"),
            ("assistant", "You're welcome!"),
        ]
        for role, content in turns:
            if role == "user":
                session.add_user_message(content)
            else:
                session.add_assistant_message(content)

        assert len(session.messages) == 6
        api = session.to_api_messages()
        assert len(api) == 6
        assert api[0] == {"role": "user", "content": "What is 2+2?"}
        assert api[1] == {"role": "assistant", "content": "4"}

    def test_trim_preserves_recent(self) -> None:
        session = ChatSession(max_messages=3)
        for i in range(10):
            session.add_user_message(f"msg-{i}")
        assert len(session.messages) == 3
        assert session.messages[0].content == "msg-7"
        assert session.messages[2].content == "msg-9"

    def test_clear_and_reuse(self) -> None:
        session = ChatSession()
        session.add_user_message("hello")
        session.add_assistant_message("hi")
        assert len(session.messages) == 2
        session.clear()
        assert len(session.messages) == 0
        session.add_user_message("new start")
        assert len(session.messages) == 1


@pytest.mark.integration
class TestOllamaModelDomain:
    def test_model_creation(self) -> None:
        model = OllamaModel(
            name="llama3:8b",
            size=4_700_000_000,
            modified_at="2024-06-01T00:00:00Z",
            family="llama",
            parameter_size="8B",
            quantization="Q4_0",
        )
        assert model.name == "llama3:8b"
        assert model.size == 4_700_000_000
        assert model.family == "llama"
        assert model.parameter_size == "8B"
        assert model.quantization == "Q4_0"

    def test_model_is_frozen(self) -> None:
        model = OllamaModel("m", 0, "", "", "", "")
        with pytest.raises(AttributeError):
            model.name = "changed"  # type: ignore[misc]


@pytest.mark.integration
class TestChatMessageDomain:
    def test_message_creation(self) -> None:
        msg = ChatMessage(role="user", content="hello", timestamp="2024-01-01T00:00:00Z")
        assert msg.role == "user"
        assert msg.content == "hello"

    def test_message_is_frozen(self) -> None:
        msg = ChatMessage(role="user", content="hello", timestamp="t")
        with pytest.raises(AttributeError):
            msg.content = "changed"  # type: ignore[misc]
