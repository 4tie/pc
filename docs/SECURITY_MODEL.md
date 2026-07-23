# Security Model — Windows Control Center

## Privilege Model

The application starts without administrator privileges.
Elevation is requested only when a specific operation requires it.
No automatic elevation at startup.
No repeated elevation loops.

## Risk Levels

| Level     | Examples                                      | Required Safeguards                              |
|-----------|-----------------------------------------------|--------------------------------------------------|
| READ_ONLY | List processes, read registry                 | None                                             |
| LOW       | Flush DNS, empty temp folder                  | Brief user confirmation                          |
| MODERATE  | Stop non-critical service, disable startup    | Confirmation dialog with operation preview       |
| HIGH      | Modify protected registry, install drivers    | Confirmation + elevation + audit record          |
| CRITICAL  | Disable security, modify boot config          | Blocked by default; advanced mode required       |

CRITICAL operations must be blocked unless `advanced_mode.enable_critical_operations` is explicitly set.

## Secrets Policy

- No API keys, tokens, or passwords in source code.
- No secrets in log files (enforced by the redaction processor).
- No secrets in configuration JSON.
- AI provider configuration stores only the endpoint URL and model name, never credentials in plain logs.

## Command Execution

- No `shell=True` without a documented, reviewed justification.
- No command construction from unvalidated user input.
- PowerShell scripts are stored in reviewed infrastructure directories, not scattered in UI classes.
- Command execution results are never fabricated; actual exit codes and output are inspected.

## Registry Safety

- All registry access is through a typed adapter.
- Hive, path, name, type, and data are validated before any write.
- Registry view (32-bit vs 64-bit) is always explicit.
- A backup is written before any modification.

## UI Security Boundaries

UI classes must never call:
- `subprocess`, `os.system`, `PowerShell`
- `winreg` or any registry API
- `psutil` process-termination methods
- WMI, COM, or pywin32 directly

All system calls are routed through typed service interfaces.
