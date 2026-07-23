# Phase 5 Plan — Installed Software, Winget, Windows Update, Drivers

**Status:** 🔄 In Progress  
**Date:** 2026-07-23  

---

## Objective

Build the infrastructure services and UI layer for four Windows management modules: Installed Software, Winget Package Manager, Windows Update, and Device Drivers — each with domain models, services, ViewModels, and views.

## Scope

### 1. Domain Models (`domain/models/system.py`)
Add frozen dataclasses:
- `InstalledSoftwareInfo` — name, version, publisher, install_date, uninstall_string
- `WingetPackage` — id, name, version, available_version, source
- `WindowsUpdate` — kb_article, title, description, severity, status, download_size
- `DriverInfo` — provider, date, version, device_class, inf_name, device_id

### 2. Error Classes (`core/errors/base.py`)
- `InstalledSoftwareOperationError` — for installed software query failures

### 3. Core Services

#### a. `InstalledSoftwareService` (`core/services/installed_software_service.py`)
- `list_installed() -> list[InstalledSoftwareInfo]` — reads from registry Uninstall keys (HKLM + HKCU)
- `get_software(name) -> InstalledSoftwareInfo | None`
- Uses `winreg` (guarded) via `RegistryAdapter` pattern, falls back to PowerShell

#### b. `WingetService` (`core/services/winget_service.py`)
- `list_installed() -> list[WingetPackage]` — runs `winget list`
- `search(query) -> list[WingetPackage]` — runs `winget search`
- `install(package_id) -> OperationResult` — runs `winget install --id <id> --accept-package-agreements`
- `uninstall(package_id) -> OperationResult` — runs `winget uninstall --id <id>`
- `upgrade(package_id) -> OperationResult` — runs `winget upgrade --id <id>`
- Routes through `PowerShellService` or `CommandExecutor`

#### c. `WindowsUpdateService` (`core/services/windows_update_service.py`)
- `list_updates() -> list[WindowsUpdate]` — uses PowerShell `Get-HotFix` or `winget upgrade` as discovery
- `check_for_updates() -> list[WindowsUpdate]` — triggers `wuauclt /detectnow` / PowerShell check
- `install_update(kb_article) -> OperationResult` — confirmation-gated install
- Risk level: HIGH for install

#### d. `DriverService` (`core/services/driver_service.py`)
- `list_drivers() -> list[DriverInfo]` — parses `driverquery` or PowerShell `Get-WindowsDriver`
- `export_drivers(destination) -> OperationResult` — runs `dism /online /export-driver`
- Risk level: MODERATE for export

### 4. ViewModels (following Phase 4 pattern)

| Module | ViewModel | Key Methods |
|--------|-----------|-------------|
| `installed_software/` | `InstalledSoftwareViewModel` | `load_software()`, `set_filter()`, `refresh()` |
| `winget/` | `WingetViewModel` | `load_installed()`, `search()`, `install()`, `uninstall()`, `upgrade()`, `set_filter()` |
| `windows_update/` | `WindowsUpdateViewModel` | `load_updates()`, `check_for_updates()`, `install_update()`, `set_filter()` |
| `drivers/` | `DriverViewModel` | `load_drivers()`, `export_drivers()`, `set_filter()` |

### 5. Views (following Phase 4 pattern)

| Module | View | Columns | Buttons |
|--------|------|---------|---------|
| `installed_software/` | `InstalledSoftwareView` | Name, Version, Publisher, Install Date | (read-only, no action buttons) |
| `winget/` | `WingetView` | ID, Name, Version, Available, Source | Install, Uninstall, Upgrade |
| `windows_update/` | `WindowsUpdateView` | KB, Title, Severity, Status, Size | Install |
| `drivers/` | `DriversView` | Provider, Date, Version, Device Class, INF | Export |

### 6. Module Registration (`app/bootstrap.py`)
- Flip `installed_software`, `winget`, `windows_update`, `drivers` from `PLANNED` to `AVAILABLE`
- Wire view factories for all four modules

### 7. Tests
- Unit tests for each ViewModel (load/filter/action)
- Unit tests for each core service (mocked infrastructure)
- Ruff + mypy clean

## Acceptance Criteria

- [ ] Domain models for all four modules
- [ ] Core services with mocked infrastructure tests
- [ ] ViewModels with load/filter/action logic
- [ ] Views with SortableTable, SearchField, ConfirmationDialog
- [ ] Module descriptors activated in bootstrap
- [ ] View factories wired in bootstrap
- [ ] Unit tests with mocked infrastructure
- [ ] Ruff clean, mypy clean
- [ ] 382+ tests passing (no regressions)
