# Project Contract — Windows Control Center

**Version:** 1.0  
**Established:** Phase 0  
**Status:** Permanent — changes require an ADR and explicit approval

---

## Product Identity

**Application name:** Windows Control Center  
**Target OS:** Windows 10 22H2 and supported Windows 11 versions  
**Architecture:** 64-bit Windows  
**Nature:** Production application — not a prototype, demo, or proof of concept

---

## Non-Negotiable Rules

1. No fake system data in production code paths. Mocks are allowed only in automated tests.
2. No empty or nonfunctional UI controls.
3. No silent exception swallowing.
4. No hardcoded machine-specific paths.
5. No secrets in source code.
6. No destructive operations without confirmation.
7. No administrator operations from normal UI code.
8. Every state-changing action must pass through the operation framework.
9. The platform check must happen at startup. On unsupported platforms: show a clear message and exit.
10. Windows-specific integration tests must run on a real Windows environment or Windows CI runner.

---

## Required Technology Stack

- Python 3.11+
- PySide6 (Qt Widgets — no QML, no Electron, no browser wrapper)
- pyproject.toml with pinned compatible versions
- Pydantic for typed models and configuration
- structlog for structured logging
- psutil for cross-platform process/system info
- pywin32 for Windows API integration (Windows only, guarded)
- pytest + pytest-qt
- Ruff, mypy (strict), coverage.py, pre-commit
- GitHub Actions with Windows runners
- PowerShell only through a controlled execution service

---

## Architecture Boundaries (Permanent)

```
UI → ViewModel → Service → Infrastructure → Domain
```

- UI may only call ViewModel methods and react to signals.
- ViewModels may only call typed service interfaces.
- Services implement use cases. No raw command strings.
- Infrastructure adapters call Windows APIs, PowerShell, registry, etc.
- Domain models and enums must not import PySide6.

---

## Phase Protocol

Each phase requires:
1. A written plan (`docs/phases/phase_NN_plan.md`)
2. Explicit approval (`APPROVE PHASE N`)
3. Implementation with full quality checks
4. A phase report (`docs/phases/phase_NN_report.md`)
5. Updated `docs/PROGRESS.md`

No phase may begin before the previous phase is complete and reported.
