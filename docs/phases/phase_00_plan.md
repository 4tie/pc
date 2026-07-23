# Phase 0 — Repository Audit, Foundation, and Engineering Rules

**Status:** PLANNED — awaiting `APPROVE PHASE 0`  
**Date:** 2026-07-23  
**Author:** Principal Architect (AI Agent)

---

## 1. Repository Audit

### 1.1 Current State

| Item | Finding |
|---|---|
| Existing application code | None |
| Existing structure | None |
| Existing tests | None |
| Existing documentation | None |
| Existing dependencies | None |
| Existing configuration | `.replit` (Python 3.11 module only) |
| Files to preserve | None |
| Migration risks | None — clean start |
| Technology conflicts | None |

### 1.2 Runtime Environment

- Replit container running NixOS
- Python 3.11 currently configured via `.replit`
- Python 3.12 must be configured (per project contract)
- No virtual environment, no `pyproject.toml`, no lock file
- No Git history beyond initial commit

### 1.3 Conclusions

The repository is empty. There is no existing code to preserve, no migration risk, and no deviations from the required structure to explain. Phase 0 starts from zero.

---

## 2. Implementation Plan

### 2.1 Python Version

Change the Replit environment from Python 3.11 to Python 3.12 in `.replit` and `replit.nix`.

### 2.2 Tooling and Dependency Configuration

Create `pyproject.toml` using the `[project]` table and `[tool.*]` sections:

- **Runtime dependencies** (pinned to compatible ranges):
  - `PySide6 ~= 6.7`
  - `psutil ~= 5.9`
  - `pydantic ~= 2.7`
  - `structlog ~= 24.2`
  - `pywin32` (Windows-only, guarded in code)

- **Development dependencies** (extras group `dev`):
  - `pytest ~= 8.2`
  - `pytest-qt ~= 4.4`
  - `pytest-cov ~= 5.0`
  - `ruff ~= 0.4`
  - `mypy ~= 1.10`
  - `pre-commit ~= 3.7`
  - `types-psutil`

- **Tool configuration sections** in `pyproject.toml`:
  - `[tool.ruff]` — line length 100, target Python 3.12, select standard rule sets
  - `[tool.mypy]` — strict mode, Python 3.12, disallow untyped defs
  - `[tool.pytest.ini_options]` — testpaths, markers, asyncio mode
  - `[tool.coverage.run]` — source, omit patterns

### 2.3 Source Package Skeleton

Create the `src/windows_control_center/` package with the following structure.
Only `__init__.py` and `__main__.py` will contain substantive startup logic.
Every other directory gets an `__init__.py` only — **no placeholder behavior, no fake data**.

```
src/
  windows_control_center/
    __init__.py              ← package version constant
    __main__.py              ← entry point, calls bootstrap

    app/
      __init__.py
      bootstrap.py           ← wires container, logging, config, starts app
      application.py         ← QApplication subclass
      dependency_container.py ← DI container (simple dict-registry pattern)
      lifecycle.py           ← AppLifecycle enum + shutdown coordinator

    core/
      commands/     __init__.py
      configuration/
        __init__.py
        schema.py            ← AppConfig Pydantic model (versioned)
        loader.py            ← load/validate/migrate config from disk
      errors/
        __init__.py
        base.py              ← AppError base + all typed error classes
      events/       __init__.py
      logging/
        __init__.py
        setup.py             ← structlog + rotating file + audit log setup
        redaction.py         ← log processor that strips sensitive fields
      operations/
        __init__.py
        model.py             ← OperationRequest, OperationResult, RiskLevel enum
        framework.py         ← OperationFramework base class + registry
      permissions/  __init__.py
      platform/
        __init__.py
        detection.py         ← is_windows(), require_windows(), version info
      security/     __init__.py
      tasks/
        __init__.py
        runner.py            ← TaskRunner (QThreadPool-based), TaskState enum
      telemetry/    __init__.py
      validation/   __init__.py

    domain/
      models/       __init__.py
      enums/        __init__.py
      value_objects/ __init__.py

    infrastructure/
      windows/      __init__.py
      powershell/   __init__.py
      persistence/  __init__.py
      processes/    __init__.py
      registry/     __init__.py
      networking/   __init__.py
      updates/      __init__.py
      winget/       __init__.py

    modules/
      __init__.py
      registry.py            ← ModuleRegistry + ModuleDescriptor protocol
      home/         __init__.py
      system_information/ __init__.py
      services/     __init__.py
      startup/      __init__.py
      task_manager/ __init__.py
      installed_software/ __init__.py
      winget/       __init__.py
      windows_update/ __init__.py
      drivers/      __init__.py
      registry_editor/ __init__.py
      cleanup/      __init__.py
      security/     __init__.py
      network/      __init__.py
      backup/       __init__.py
      tweaks/       __init__.py
      ai_assistant/ __init__.py
      settings/     __init__.py

    ui/
      main_window/  __init__.py
      navigation/   __init__.py
      dialogs/      __init__.py
      notifications/ __init__.py
      tables/       __init__.py
      widgets/      __init__.py
      themes/       __init__.py
      resources/    __init__.py

    resources/
      icons/        (empty, .gitkeep)
      translations/ (empty, .gitkeep)
      styles/       (empty, .gitkeep)
```

### 2.4 Substantive Implementations in Phase 0

The following modules will have real, tested logic — not stubs:

#### `core/platform/detection.py`
- `is_windows() -> bool`
- `get_windows_version() -> WindowsVersionInfo | None`
- `require_windows() -> None` — raises `UnsupportedPlatformError` if not Windows
- Tested on both Windows and non-Windows (current Replit env = Linux, tests must pass on both)

#### `core/errors/base.py`
- `AppError(Exception)` base with: `title`, `explanation`, `suggested_action`, `technical_details`, `correlation_id`
- All typed error subclasses listed in the contract

#### `core/logging/setup.py`
- `configure_logging(config: LoggingConfig) -> None`
- structlog pipeline with: timestamper, level filter, correlation ID, redaction processor
- Rotating file handler (Windows path: `%APPDATA%\WindowsControlCenter\logs\`)
- Separate audit log file
- Console handler in development mode

#### `core/logging/redaction.py`
- Processor that scrubs fields named: `password`, `token`, `secret`, `api_key`, `key`, `credential`

#### `core/configuration/schema.py`
- `AppConfig` — Pydantic `BaseModel` with sub-models:
  - `UiConfig`, `LoggingConfig`, `ThemeConfig`, `FeatureFlagsConfig`, `AdvancedModeConfig`
- Schema version field for future migration

#### `core/configuration/loader.py`
- `ConfigLoader` — loads from JSON on disk, validates with Pydantic, recovers from corruption
- Backs up corrupt config before resetting to defaults

#### `core/operations/model.py`
- `RiskLevel` enum: `READ_ONLY`, `LOW`, `MODERATE`, `HIGH`, `CRITICAL`
- `OperationRequest` dataclass
- `OperationResult` dataclass with structured success/failure fields

#### `modules/registry.py`
- `ModuleDescriptor` — dataclass with: `module_id`, `display_name`, `icon_ref`, `feature_flag`, `availability`
- `ModuleRegistry` — register, lookup, list available modules

#### `app/dependency_container.py`
- Simple typed service registry: `register(interface, instance)`, `resolve(interface)`
- No circular-dependency support needed at Phase 0

#### `app/bootstrap.py`
- `Bootstrap.run()`:
  1. Check platform → exit gracefully if not Windows (shows message, exits with code 1)
  2. Configure logging
  3. Load configuration
  4. Initialize dependency container
  5. Initialize module registry
  6. On Replit/non-Windows: stop after infrastructure init (no Qt window shown)

#### `__main__.py`
- Entry point: `python -m windows_control_center`
- Calls `Bootstrap.run()`

### 2.5 Tests

All in `tests/unit/`. None touch the actual system.

| Test file | What it tests |
|---|---|
| `test_platform_detection.py` | `is_windows()`, `require_windows()` raises on Linux |
| `test_errors.py` | All error types instantiate, carry required fields, correlation ID is unique |
| `test_logging_setup.py` | Logging initializes without error, redaction processor strips secrets |
| `test_config_schema.py` | AppConfig validates, defaults are correct, corrupt JSON triggers recovery |
| `test_config_loader.py` | Load from temp dir, missing file → defaults, corrupt → backup + defaults |
| `test_operations_model.py` | RiskLevel enum values, OperationRequest/Result field presence |
| `test_module_registry.py` | Register module, resolve by ID, list available, unknown ID raises |
| `test_dependency_container.py` | Register/resolve round-trip, resolve missing raises |

Markers configured:
- `@pytest.mark.unit`
- `@pytest.mark.integration`
- `@pytest.mark.windows_only`
- `@pytest.mark.requires_admin`
- `@pytest.mark.slow`

### 2.6 Permanent Documentation Files

| File | Content |
|---|---|
| `AGENTS.md` | Agent rules from contract |
| `docs/PROJECT_CONTRACT.md` | Full contract (source of truth) |
| `docs/ARCHITECTURE.md` | Layer diagram, boundary rules, decision summary |
| `docs/SECURITY_MODEL.md` | Privilege model, operation risk levels, secrets policy |
| `docs/TESTING_STRATEGY.md` | Test categories, markers, Windows CI policy |
| `docs/PRIVILEGE_MODEL.md` | UAC elevation model, operation permission requirements |
| `docs/MODULE_LIFECYCLE.md` | Module registration, availability, health states |
| `docs/ERROR_HANDLING.md` | Error hierarchy, UI error display rules, correlation IDs |
| `docs/DEFINITION_OF_DONE.md` | Phase completion criteria |
| `docs/PROGRESS.md` | Phase status tracker |
| `docs/CHANGELOG.md` | Unreleased section |
| `docs/adr/ADR-001-src-layout.md` | Why src-layout |
| `docs/adr/ADR-002-pydantic-config.md` | Why Pydantic over dataclasses for config |
| `docs/adr/ADR-003-structlog.md` | Why structlog over stdlib logging |

### 2.7 CI Configuration

Create `.github/workflows/ci.yml`:
- Trigger: push, pull_request
- Job 1: `lint-and-type-check` — Ubuntu runner, Ruff + mypy
- Job 2: `unit-tests` — Ubuntu runner, pytest unit tests + coverage
- Job 3: `windows-unit-tests` — Windows runner, same pytest unit tests
- Job 4: `windows-integration-tests` — Windows runner, requires `ENABLE_INTEGRATION_TESTS=true`, marked `windows_only`

### 2.8 Pre-commit Configuration

`.pre-commit-config.yaml`:
- `ruff-pre-commit` — lint + format check
- `pre-commit-hooks` — trailing whitespace, end-of-file fixer, YAML/TOML check

### 2.9 Scripts

| Script | Purpose |
|---|---|
| `scripts/development/install_dev.sh` | `pip install -e ".[dev]"` |
| `scripts/development/run_app.sh` | `python -m windows_control_center` |
| `scripts/development/lint.sh` | `ruff check src tests` |
| `scripts/development/typecheck.sh` | `mypy src` |
| `scripts/development/test_unit.sh` | `pytest tests/unit -m unit` |
| `scripts/development/test_coverage.sh` | `pytest --cov=windows_control_center --cov-report=html` |
| `scripts/windows/test_integration.bat` | Windows-only integration test runner |

---

## 3. What Phase 0 Does NOT Do

- Does not implement any module UI (system info, services, task manager, etc.)
- Does not show a real application window (no Qt display available on Replit)
- Does not call Windows APIs (would fail on Linux)
- Does not install Winget, pywin32, or any Windows-only dependency as a hard requirement
- Does not start Phase 1

---

## 4. File Count Estimate

| Category | Estimated files |
|---|---|
| Source package (src/) | ~70 files |
| Tests | ~10 files |
| Documentation | ~15 files |
| Configuration | ~6 files |
| Scripts | ~7 files |
| CI | 1 file |
| **Total** | **~109 files** |

---

## 5. Risks and Mitigations

| Risk | Mitigation |
|---|---|
| PySide6 unavailable on Replit | Bootstrap detects non-Windows and skips Qt import; platform tests still pass |
| Python 3.12 unavailable in Nix | Pin via `replit.nix`; fall back to 3.11 with documented ADR if unavailable |
| pywin32 fails to install on Linux | Mark as optional Windows extra; guarded import in all infrastructure code |
| structlog version incompatibility | Pin to `~= 24.2`, tested in CI |

---

*Awaiting: `APPROVE PHASE 0`*
