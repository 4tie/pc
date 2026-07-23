# ADR-002 — Use Pydantic v2 for configuration and domain models

**Date:** Phase 0  
**Status:** Accepted

## Decision

Use Pydantic v2 `BaseModel` for `AppConfig` and its sub-models.

## Rationale

- Pydantic v2 provides automatic validation, clear error messages, and
  schema versioning support via `model_validate` and `model_dump`.
- Frozen models (`ConfigDict(frozen=True)`) make configuration immutable
  after loading, preventing accidental mutation.
- Pydantic v2 is significantly faster than v1 and has first-class Python
  type-hint support.
- The alternative (plain dataclasses) would require manual validation logic.

## Consequences

- Configuration loading may produce `ValidationError` on corrupt data;
  `ConfigLoader` catches this and falls back to defaults.
- All config sub-models must use `ConfigDict(frozen=True)`.
- Schema migrations must increment `schema_version` and be handled in
  `ConfigLoader` before passing to `AppConfig.model_validate`.
