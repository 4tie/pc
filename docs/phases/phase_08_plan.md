# Phase 8 Plan — Local AI Assistant (Ollama)

**Status:** 🔄 In Progress
**Date:** 2026-07-23

---

## Objective

Build a local AI chat assistant module that integrates with Ollama for on-device LLM inference. The module provides a conversational UI, manages chat history, and connects to a locally running Ollama server for text generation.

## Scope

### 1. Domain Models (`domain/models/system.py`)
- `ChatMessage` — role (user/assistant/system), content, timestamp
- `OllamaModel` — name, size, modified_at, details (size, families, parameter_size, quantization)

### 2. Error Classes (`core/errors/base.py`)
- `OllamaConnectionError` — cannot reach Ollama server
- `OllamaModelNotFoundError` — requested model not installed

### 3. Core Services

#### a. `OllamaService` (`core/services/ollama_service.py`)
- `check_connection() -> OperationResult` — GET `/api/tags` to verify Ollama is running
- `list_models() -> list[OllamaModel]` — GET `/api/tags`, parse model list
- `send_message(model, messages) -> str` — POST `/api/chat` with streaming response, return accumulated text
- `pull_model(model) -> OperationResult` — POST `/api/pull` to download a model (long-running)
- Private: `_request(method, url, **kwargs)` — HTTP helper using `urllib.request` (no new dependencies)

#### b. Chat Session Management
- `ChatSession` (plain class in service): manages message history, trims to max length
- Stored in-memory only (no persistence — local AI chat is ephemeral)

### 4. ViewModels

#### `AIAssistantViewModel` (`modules/ai_assistant/viewmodel.py`)
- `check_ollama() -> bool` — verify connection on load
- `load_models() -> list[OllamaModel]` — populate model selector
- `send_message(text) -> str` — send user message, get assistant response, update history
- `clear_history()` — reset conversation
- `set_model(name)` — switch active model
- Properties: `messages`, `current_model`, `is_connected`, `is_busy`

### 5. Views

#### `AIAssistantView` (`modules/ai_assistant/view.py`)
- **Model selector**: QComboBox with available models + refresh button
- **Chat display**: QTextBrowser (read-only, HTML-formatted chat bubbles)
- **Input area**: QTextEdit (multi-line) + Send button + Clear button
- **Status bar**: connection status, model name, "thinking..." indicator
- Layout: header → model bar → chat display (stretch) → input row → status

### 6. Module Registration
- Flip `ai_assistant` from `PLANNED` to `AVAILABLE` (required_phase removed)
- Wire view factory in bootstrap

### 7. No New Dependencies
- Uses `urllib.request` for HTTP (stdlib) — no `httpx`, `aiohttp`, or `requests`
- Ollama must be running locally on default port 11434

## Acceptance Criteria

- [ ] Domain models: ChatMessage, OllamaModel
- [ ] Error classes: OllamaConnectionError, OllamaModelNotFoundError
- [ ] OllamaService with connection check, model list, send message, pull model
- [ ] ChatSession for in-memory message history management
- [ ] AIAssistantViewModel with send/clear/model switching
- [ ] AIAssistantView with chat display, input, model selector, status
- [ ] Module registered as AVAILABLE with view factory wired
- [ ] Unit tests with mocked HTTP responses
- [ ] Ruff clean, mypy clean
- [ ] No regressions: 492+ tests passing
