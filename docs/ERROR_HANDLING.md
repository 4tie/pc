# Error Handling — Windows Control Center

## Error Hierarchy

All application errors extend `AppError` from `core/errors/base.py`.

```
AppError
├── UnsupportedPlatformError
├── PermissionDeniedError
├── ElevationRequiredError
├── ValidationError
├── OperationCancelledError
├── OperationTimeoutError
├── WindowsApiError
├── PowerShellExecutionError
├── CommandExecutionError
├── RegistryOperationError
├── ServiceOperationError
├── ProcessOperationError
├── WingetOperationError
├── UpdateOperationError
├── ConfigurationError
├── PersistenceError
├── NetworkOperationError
└── FeatureUnavailableError
```

## Required Error Fields

Every `AppError` must carry:
- `title` — short human-readable title (shown as dialog heading)
- `explanation` — full human-readable explanation
- `suggested_action` — what the user can do next
- `technical_details` — shown in an expandable section
- `correlation_id` — links the error to log records (UUID)

## UI Error Display Rules

- Never expose secrets, tokens, or sensitive command arguments.
- Always show the `correlation_id` so the user can report it.
- Provide an "Open Logs" action when appropriate.
- Use a non-modal notification for minor errors.
- Use a modal dialog only for errors that block further action.
- Never use a generic "An error occurred" message — always explain specifically.

## Exception Handling Rules

- Never use empty `except` blocks.
- Never silence exceptions without logging them.
- Never invent a successful result after a failure.
- Log the full traceback at DEBUG level with the correlation ID.
- Surface a typed `AppError` (not a raw exception) to the UI layer.

## Correlation IDs

Each `AppError` auto-generates a UUID correlation ID.
The same ID is written to the log file and displayed in the UI.
This allows the user to find the exact log entry when reporting a bug.
