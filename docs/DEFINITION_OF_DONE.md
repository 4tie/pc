# Definition of Done — Windows Control Center

A phase is complete only when **all** of the following are true:

## Code Quality
- [ ] `ruff check src tests` passes with zero errors
- [ ] `mypy src` passes with zero errors in strict mode
- [ ] No `TODO`, `FIXME`, `HACK`, or `pass` used as unimplemented behaviour
- [ ] No `NotImplementedError` in reachable production paths
- [ ] No empty `except` blocks
- [ ] No broad exception suppression without logging
- [ ] No debug `print()` statements in production code
- [ ] No hardcoded machine-specific paths
- [ ] No secrets in source code

## Tests
- [ ] All unit tests pass
- [ ] All UI tests pass (where applicable)
- [ ] All previous phase tests still pass
- [ ] No tests removed to make builds pass
- [ ] No tests skipped without documented justification
- [ ] New behaviour has test coverage

## Product Integrity
- [ ] No fake system data in production code paths
- [ ] No nonfunctional UI controls (buttons that do nothing)
- [ ] Unavailable data shows "Unavailable" with a reason, not zero or empty
- [ ] Error messages contain title, explanation, suggested action, and correlation ID
- [ ] All state-changing operations use the operation framework

## Documentation
- [ ] `docs/PROGRESS.md` updated
- [ ] `docs/phases/phase_NN_report.md` created with:
  - Files created and modified
  - Architectural decisions made
  - Tests executed and results
  - Known limitations
  - Deferred work
  - Confirmation that the next phase was not started

## Phase Discipline
- [ ] Only the requested phase was implemented
- [ ] Next phase was not started
