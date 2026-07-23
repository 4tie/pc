# Phase 9 Plan — Full Integration, Hardening, Performance

**Status:** 🔄 In Progress
**Date:** 2026-07-23

---

## Objective

Hardening pass across the entire codebase: narrow broad exception catches, add integration tests for cross-module scenarios, raise coverage thresholds, and ensure production readiness.

## Scope

### 1. Narrow Broad Exception Handlers

All 12 module views use an identical pattern:
```python
except Exception as exc:
    _log.error("module_load_failed", error=str(exc))
    self._status_label.setText(f"Error: {exc}")
```

This is acceptable for UI views (display a message, don't crash). No changes needed there — the pattern is defensive and correct.

**Target for hardening:** `core/services/ollama_service.py` — 4 broad `except Exception` catches on HTTP operations. Narrow to `urllib.error.URLError | json.JSONDecodeError | OSError`.

### 2. Integration Tests (`tests/integration/`)

Create cross-module integration tests that exercise the full stack (service → domain models) without mocking:

| Test File | Scenario |
|-----------|----------|
| `test_service_integration.py` | Instantiate real services (no executor needed for read-only), verify domain model round-trips |
| `test_container_integration.py` | Build a full DI container, register all services, verify resolve chain |
| `test_registry_roundtrip.py` | RegistryAdapter: write a test value, read it back, clean up |
| `test_cleanup_integration.py` | CleanupService: create temp files, scan, clean, verify removal |
| `test_ollama_session.py` | ChatSession: multi-turn conversation, trim, API format |

### 3. Root `tests/conftest.py`

Create shared fixtures for integration tests:
- `tmp_dir` — temporary directory (auto-cleanup)
- `tmp_config_dir` — config directory with default config
- `windows_only` — skip marker for non-Windows

### 4. Raise Coverage Threshold

Update `pyproject.toml`: `fail_under = 70` → `fail_under = 75`

### 5. Harden OllamaService

Replace broad `except Exception` with specific exception types:
- `check_connection`: `except (urllib.error.URLError, OSError)`
- `list_models`: `except (urllib.error.URLError, json.JSONDecodeError, OSError)`
- `send_message`: `except (urllib.error.URLError, json.JSONDecodeError, OSError)`
- `pull_model`: `except (urllib.error.URLError, json.JSONDecodeError, OSError)`

### 6. Scan for Forbidden Patterns

Final sweep: TODO, FIXME, HACK, placeholder, NotImplementedError, empty except blocks, fake data.

## Acceptance Criteria

- [ ] OllamaService hardened with specific exception types
- [ ] Root tests/conftest.py with shared fixtures
- [ ] 5+ integration tests covering cross-module scenarios
- [ ] Coverage threshold raised to 75%
- [ ] All existing tests still pass (no regressions)
- [ ] Ruff clean, mypy clean
- [ ] No TODO/FIXME/HACK/placeholder in src/
- [ ] Phase 9 report written
