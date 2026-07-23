---
name: Phase 0 Foundation
description: Key environment constraints and decisions made during Phase 0 of Windows Control Center
---

## Environment Constraints

- Python 3.11 only (3.12 not in Replit NixOS PATH). See ADR-004.
- PySide6 cannot be exercised on Replit Linux: `libzstd.so.1` missing. Bootstrap guards Qt import so non-Windows tests pass cleanly.
- `pytest-qt` moved to optional `[ui]` extra (not in `[dev]`). Loading it without Qt libs causes INTERNALERROR at pytest startup.
- structlog 24.x, Pydantic 2.7, pytest 8.x all install and work fine.

## Build System

- `build-backend = "setuptools.build_meta"` (NOT `setuptools.backends.legacy:build` — that syntax fails on this pip version).
- Package installed with `pip install -e ".[dev]"`.

## What Works on Replit Linux

- All unit tests (174) pass: platform detection, errors, logging, config, operations model, module registry, DI container, bootstrap.
- `ruff check src tests` — passes.
- `mypy src` — passes (69 source files, strict mode).
- Bootstrap runs fully (infra only, exits with code 1 on non-Windows as designed).

## Ruff Config Note

Rules `ANN101` and `ANN102` were removed from Ruff and must not appear in the `ignore` list (causes a warning). `TC001` and `TC003` are suppressed globally to avoid false positives on runtime-used imports.

## Phase Discipline

Each phase needs: plan doc → `APPROVE PHASE N` from user → implement → report.
Phase 1 prompt is already on file at `attached_assets/Pasted-Prompt-1-...txt`.
