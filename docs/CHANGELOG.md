# Changelog — Windows Control Center

All notable changes will be documented in this file.
Format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

---

## [Unreleased]

### Added (Phase 0)
- Project foundation, engineering rules, and permanent documentation
- `pyproject.toml` with pinned dependencies (PySide6, psutil, pydantic, structlog)
- Full `src/windows_control_center/` package skeleton with src-layout
- `core/platform/detection.py` — `is_windows()`, `require_windows()`, `WindowsVersionInfo`
- `core/errors/base.py` — typed error hierarchy (17 error types)
- `core/logging/setup.py` — structlog-based logging with rotating files and audit log
- `core/logging/redaction.py` — sensitive field redaction processor
- `core/configuration/schema.py` — Pydantic `AppConfig` with versioned schema
- `core/configuration/loader.py` — load/validate/recover-from-corruption
- `core/operations/model.py` — `RiskLevel`, `OperationRequest`, `OperationResult`
- `core/operations/framework.py` — `OperationFramework` abstract base
- `modules/registry.py` — `ModuleRegistry` + `ModuleDescriptor`
- `app/dependency_container.py` — typed DI container
- `app/bootstrap.py` — full startup sequence with graceful non-Windows exit
- `app/lifecycle.py` — `AppLifecycle` enum
- All 17 planned modules registered (16 as PLANNED for later phases)
- Unit test suite: 9 test files, comprehensive coverage of all Phase 0 components
- `AGENTS.md` — permanent AI agent rules
- `docs/PROJECT_CONTRACT.md`, `docs/ARCHITECTURE.md`, and all other permanent docs
- `docs/adr/` — ADR-001 through ADR-004
- `.github/workflows/ci.yml` — Ubuntu + Windows CI pipeline
- Development scripts
