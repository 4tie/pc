# Module Lifecycle — Windows Control Center

## Registration

Modules are registered at startup via `ModuleRegistry.register()`.
Registration accepts a `ModuleDescriptor` and is idempotent — duplicate IDs raise `KeyError`.
The registry is locked after all modules are registered to prevent runtime mutations.

## Availability States

| State                    | Meaning                                              |
|--------------------------|------------------------------------------------------|
| AVAILABLE                | Module is implemented and functional                 |
| PLANNED                  | Scheduled for a future phase; not yet implemented    |
| UNAVAILABLE_PLATFORM     | Current Windows version does not support the module  |
| UNAVAILABLE_PERMISSION   | User lacks required permissions                      |
| UNAVAILABLE_FEATURE_FLAG | Gated behind a disabled feature flag                 |
| UNAVAILABLE_DEPENDENCY   | Required Windows feature is absent                   |

## Unavailable Module Display

When a user navigates to a PLANNED or unavailable module, the UI shows:
- Module name
- Clear availability message
- Required phase number (for PLANNED modules)
- No fake action buttons
- No fake data

## Module Initialization Failures

If a module's view or service fails to initialize, the error is isolated.
The rest of the application continues operating.
The failed module displays an error state rather than crashing the app.

## Shutdown Hooks

Each module may register a shutdown hook that is called during clean shutdown.
Hooks must complete within a configurable timeout.
Hooks must not perform UI updates (Qt may already be shutting down).
