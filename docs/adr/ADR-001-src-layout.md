# ADR-001 — Use src-layout for the Python package

**Date:** Phase 0  
**Status:** Accepted

## Decision

Place the application package under `src/windows_control_center/` rather than
directly in the repository root.

## Rationale

The src-layout prevents the source tree from being importable without an
explicit `pip install -e .`. This catches import-path errors early, prevents
accidental imports of the un-installed package during test runs, and matches
the project contract requirement.

## Consequences

- `pyproject.toml` must set `[tool.setuptools.packages.find] where = ["src"]`.
- All test and CI runs must install the package in editable mode first.
- `mypy_path = "src"` is set in `pyproject.toml`.
