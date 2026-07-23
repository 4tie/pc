# Phase 6 Plan — Network, Security, Registry, Backup, Restore Points

**Status:** 🔄 In Progress  
**Date:** 2026-07-23  

---

## Objective

Build infrastructure services and UI for five Windows management modules: Network diagnostics, Security (Defender/firewall), Registry Editor, Backup, and System Restore Points.

## Scope

### 1. Domain Models (`domain/models/system.py`)
- `NetworkAdapter` — name, status, ip_address, mac_address, dns_servers, speed
- `FirewallRule` — name, direction, action, enabled, profile, program
- `RestorePoint` — sequence_number, description, creation_time, restore_type

### 2. Error Classes
- `SecurityOperationError` (missing)
- `BackupOperationError` (missing)
- `FirewallOperationError` (missing)

### 3. Core Services

#### a. `NetworkService` (`core/services/network_service.py`)
- `list_adapters() -> list[NetworkAdapter]` — PowerShell `Get-NetAdapter`
- `flush_dns() -> OperationResult` — runs `ipconfig /flushdns`
- `reset_tcp_ip() -> OperationResult` — runs `netsh int ip reset` (HIGH risk)
- `get_dns_servers() -> list[str]` — PowerShell `Get-DnsClientServerAddress`

#### b. `SecurityService` (`core/services/security_service.py`)
- `get_defender_status() -> dict[str, str]` — PowerShell `Get-MpComputerStatus`
- `list_firewall_rules() -> list[FirewallRule]` — PowerShell `Get-NetFirewallRule`
- `enable_defender_realtime() -> OperationResult`
- `disable_defender_realtime() -> OperationResult` (HIGH risk, requires elevation)

#### c. `RegistryEditorService` (`core/services/registry_editor_service.py`)
- `list_keys(hive, path) -> list[str]` — enumerate subkeys via RegistryAdapter
- `list_values(hive, path) -> list[RegistryValue]` — enumerate values
- `read_value(hive, path, name) -> RegistryValue` — delegates to RegistryAdapter
- `write_value(hive, path, name, type, data) -> OperationResult` — delegates to RegistryAdapter

#### d. `BackupService` (`core/services/backup_service.py`)
- `create_restore_point(description) -> OperationResult` — PowerShell `Checkpoint-Computer`
- `list_restore_points() -> list[RestorePoint]` — PowerShell `Get-ComputerRestorePoint`
- `restore_to_point(sequence) -> OperationResult` — `Restore-Computer` (CRITICAL risk)

### 4. ViewModels

| Module | ViewModel | Key Methods |
|--------|-----------|-------------|
| `network/` | `NetworkViewModel` | `load_adapters()`, `flush_dns()`, `reset_tcp_ip()`, `set_filter()` |
| `security/` | `SecurityViewModel` | `load_defender_status()`, `load_firewall_rules()`, `toggle_realtime()`, `set_filter()` |
| `registry_editor/` | `RegistryEditorViewModel` | `navigate()`, `list_keys()`, `list_values()`, `read_value()`, `write_value()` |
| `backup/` | `BackupViewModel` | `load_restore_points()`, `create_restore_point()`, `restore_to_point()` |

### 5. Views

| Module | View | Key UI Elements |
|--------|------|----------------|
| `network/` | `NetworkView` | SortableTable + SearchField + Flush DNS button + Reset TCP/IP button |
| `security/` | `SecurityView` | Defender status panel + SortableTable (firewall rules) + SearchField + Toggle button |
| `registry_editor/` | `RegistryEditorView` | Path bar + tree-like key list + SortableTable (values) + New Value button |
| `backup/` | `BackupView` | SortableTable (restore points) + Create button + Restore button |

### 6. Module Registration
- Flip `network`, `security`, `registry_editor`, `backup` from `PLANNED` to `AVAILABLE`
- Wire view factories for all 4 new modules

## Acceptance Criteria

- [ ] Domain models for NetworkAdapter, FirewallRule, RestorePoint
- [ ] Error classes: SecurityOperationError, BackupOperationError, FirewallOperationError
- [ ] Core services with mocked infrastructure tests
- [ ] ViewModels with load/filter/action logic
- [ ] Views with SortableTable, SearchField, ConfirmationDialog
- [ ] Module descriptors activated in bootstrap
- [ ] View factories wired in bootstrap
- [ ] Unit tests with mocked infrastructure
- [ ] Ruff clean, mypy clean
- [ ] 430+ tests passing (no regressions)
