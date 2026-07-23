# AGENTS.md — Windows Control Center

This file governs every AI coding agent working on this repository.
Read it before touching any file.

---

## Mandatory Pre-Edit Checklist

Before modifying any file:

1. Read `docs/PROJECT_CONTRACT.md`.
2. Read `docs/ARCHITECTURE.md`.
3. Read `docs/PROGRESS.md`.
4. Read the phase plan for the current phase.
5. Read the phase report for all completed phases.
6. Inspect the existing implementation of every file you intend to change.
7. Identify files that must not be modified (unrelated to the current task).

---

## Non-Negotiable Rules

### Inspection
- Inspect before editing. Never assume the current state of a file.
- Preserve all existing working behavior from previous phases.
- Never rewrite unrelated files.

### Tests
- Never remove tests to make builds pass.
- Never skip or disable tests without a documented justification.
- Add tests for every new behavior.
- Tests must use mocked infrastructure. Never modify the developer's real
  registry, services, startup entries, firewall, or system files.

### Errors and Exceptions
- Never silence exceptions without logging.
- Never use empty `except` blocks.
- Never hide failed commands.
- Never invent successful results.
- Every user-visible error must include: title, explanation, suggested action,
  technical details, and a correlation ID.

### UI and Behavior
- Never create fake UI controls (buttons that do nothing).
- Never use fake system data or mocked production data in the running application.
- Never display zero as a substitute for unavailable data.
- Display "Unavailable" with a reason when data cannot be retrieved.
- Mocks are permitted **only** inside automated tests.

### Security and Safety
- Never hardcode machine-specific paths.
- Never store secrets in source code.
- Never run destructive operations without user confirmation.
- Never perform administrator operations through normal UI code.
- Use typed service interfaces. Never call PowerShell, subprocess, winreg,
  psutil, WMI, COM, or pywin32 directly from UI or view-model classes.
- Never construct shell commands from unvalidated user input.
- Never use `shell=True` without a documented, reviewed justification.

### Architecture
- Respect layer boundaries: UI → ViewModel → Service → Infrastructure → Domain.
- Domain models must not import PySide6.
- Infrastructure adapters must not import UI classes.
- Use the dependency container for service resolution. No hidden globals.
- All state-changing operations must pass through the operation framework.

### Documentation
- Update `docs/PROGRESS.md` at the end of every phase.
- Create `docs/phases/phase_NN_report.md` when completing a phase.
- Document every architectural deviation in `docs/adr/`.

### Phase Discipline
- Stop when the requested phase is complete.
- Do not begin the next phase automatically.
- Present the phase plan before implementing. Wait for explicit approval.
- Do not reduce approved scope.

---

## Architecture Layers (Enforced Boundaries)

```
UI (PySide6 widgets)
  ↓ signals/slots only
ViewModel (state, validation, async coordination)
  ↓ typed service calls
Application/Service (use cases)
  ↓ typed adapter calls
Infrastructure (Windows APIs, PowerShell, registry, processes)
  ↓
Domain (models, enums, value objects — no PySide6)
```

No layer may skip levels or call upward.

---

## Platform Policy

- The production application targets Windows 10 22H2 and supported Windows 11.
- On unsupported platforms: show a clear message and exit gracefully.
- Never replace unavailable Windows functionality with fake data.
- Windows-specific integration tests must run on real Windows or Windows CI runners.
- Development and code editing may happen on any platform.

---

## Risk Classification

Operations are classified by risk. Higher risk requires stronger safeguards:

| Level      | Examples                                      | Safeguards                              |
|------------|-----------------------------------------------|-----------------------------------------|
| READ_ONLY  | List processes, read registry values          | None required                           |
| LOW        | Flush DNS, empty temp directory               | Brief confirmation                      |
| MODERATE   | Stop a non-critical service, disable startup  | Confirmation dialog with preview        |
| HIGH       | Modify protected registry, install drivers    | Confirmation + elevation + audit log    |
| CRITICAL   | Disable security, modify boot config          | Blocked by default; advanced mode only  |

---

## Verification Before Claiming Completion

Before reporting a phase as complete:

1. Compare implementation against every requirement and acceptance criterion.
2. List any requirement that is incomplete, mocked, skipped, or not tested.
3. Run `ruff check src tests`.
4. Run `mypy src`.
5. Run all unit tests.
6. Run all UI tests where applicable.
7. Confirm all previous-phase tests still pass.
8. Search for `TODO`, `FIXME`, `HACK`, `pass` as unimplemented behavior,
   `NotImplementedError` in reachable paths, placeholder text, fake data,
   empty exception handlers, and debug prints.
9. Fix every issue introduced by the current phase.
10. Update the phase report with exact commands and results.
