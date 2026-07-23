# Privilege Model — Windows Control Center

## Startup Behaviour

The application starts without requesting administrator privileges.
The manifest sets `requestedExecutionLevel` to `asInvoker`.
No UAC prompt appears at normal launch.

## Elevation Flow

When an operation requires elevation:
1. Show a clear explanation of what will happen and why elevation is needed.
2. Offer the user a choice: elevate or cancel.
3. If the user approves, re-launch the process with `runas` verb.
4. Preserve non-sensitive application state across the elevation restart.
5. If the user cancels, record an `ElevationRequiredError` and surface it in the UI.
6. Never loop the elevation request.

## Read-Only First Policy

Every module must provide its read-only functionality without elevation.
Examples:
- Services: list and view properties — no elevation
- Task Manager: list processes — no elevation
- Registry: browse and read values — no elevation

Only state-changing operations at HIGH or CRITICAL risk require elevation.

## Operation-Level Permission Declarations

Each `OperationRequest` carries `requires_elevation: bool`.
This is declared by the infrastructure adapter, not inferred by the UI.
The ViewModel checks this flag and triggers the elevation flow before execution.

## Administrator Status Detection

The current elevation status is detected at startup and stored in application state.
It is re-checked before any HIGH or CRITICAL operation.
The UI displays a persistent indicator when running elevated.
