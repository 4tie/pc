# ADR-004 — Use Python 3.11 instead of 3.12

**Date:** Phase 0  
**Status:** Accepted

## Context

The project contract specifies Python 3.12. The Replit NixOS environment used
for development and CI does not currently provide Python 3.12 in its default
channel. `python3.12` is not found in the PATH.

## Decision

Use Python 3.11 for development and CI within the Replit environment.
Set `requires-python = ">=3.11"` in `pyproject.toml`.
Write code that is compatible with Python 3.11+.

## Migration Path

When Python 3.12 becomes available in the Replit environment:
1. Update `.replit` modules to `python-3.12`.
2. Change `target-version` in `[tool.ruff]` to `py312`.
3. Update `python_version` in `[tool.mypy]` to `3.12`.
4. Run the full test suite and fix any incompatibilities.

## Consequences

- `from __future__ import annotations` is used in all source files to
  enable postponed evaluation of annotations (a 3.12 default behaviour).
- No 3.12-exclusive syntax is used.
- The production Windows build targets Python 3.12 when possible.
