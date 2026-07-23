# Phase 3 Plan — Windows Core Integration, System Information

**Status:** 🔄 In Progress  
**Date:** 2026-07-23  

---

## Objective

Build the infrastructure layer for Windows system integration: controlled command execution, PowerShell service, process/service/startup management, and registry access — all behind typed service interfaces.

## Scope

### 1. Command Execution Service (`core/commands/executor.py`)
- `CommandExecutor` — controlled subprocess wrapper
- `CommandResult` dataclass (exit_code, stdout, stderr, duration_ms)
- Timeout enforcement, no `shell=True` by default
- `CommandExecutionError` on failure

### 2. PowerShell Service (`core/commands/powershell.py`)
- `PowerShellService` — wraps CommandExecutor for .ps1 scripts
- Script validation (path exists, file is .ps1)
- Execution policy bypass via `-ExecutionPolicy Bypass`
- `PowerShellExecutionError` on failure

### 3. Domain Models (`domain/models/`)
- `ProcessInfo` — pid, name, cpu_percent, memory_mb, status, username, create_time
- `ServiceInfo` — name, display_name, status, start_type, pid, description
- `StartupItem` — name, path, location, enabled, command

### 4. Process Service (`core/services/process_service.py`)
- `ProcessService` — typed interface over psutil
- `list_processes()` → `list[ProcessInfo]`
- `get_process(pid)` → `ProcessInfo`
- `terminate_process(pid)` → `OperationResult`
- Risk classification per operation

### 5. Service Management (`core/services/windows_service.py`)
- `WindowsServiceManager` — typed interface over subprocess/sc.exe
- `list_services()` → `list[ServiceInfo]`
- `start_service(name)` / `stop_service(name)` → `OperationResult`
- Risk classification per operation

### 6. Startup Manager (`core/services/startup_service.py`)
- `StartupService` — typed interface over registry + startup folders
- `list_startup_items()` → `list[StartupItem]`
- `enable_startup_item(name)` / `disable_startup_item(name)` → `OperationResult`

### 7. Registry Adapter (`core/platform/registry.py`)
- `RegistryAdapter` — typed wrapper over winreg
- `read_value(hive, path, name)` → `RegistryValue`
- `write_value(hive, path, name, type, data)` → `OperationResult`
- `backup_before_write()` pattern

## Acceptance Criteria

- [x] Command executor with timeout and error handling
- [x] PowerShell service with script validation
- [x] Domain models for Process, Service, StartupItem
- [x] Process service with list/get/terminate
- [x] Windows service manager with list/start/stop
- [x] Startup service with list/enable/disable
- [x] Registry adapter with read/write/backup
- [x] All operations produce OperationResult
- [x] Risk levels assigned to state-changing operations
- [x] Unit tests with mocked infrastructure
- [x] Ruff clean
- [x] Mypy clean
