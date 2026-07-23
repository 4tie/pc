# Phase 5 Report — Installed Software, Winget, Windows Update, Drivers

**Date:** 2026-07-23
**Status:** Complete

---

## Deliverables

### Domain Models (`domain/models/system.py`)
| Model | Fields |
|-------|--------|
| `InstalledSoftwareInfo` | name, version, publisher, install_date, uninstall_string |
| `WingetPackage` | id, name, version, available_version, source |
| `WindowsUpdate` | kb_article, title, description, severity, status, download_size |
| `DriverInfo` | provider, date, version, device_class, inf_name, device_id |

### Error Classes (`core/errors/base.py`)
- `InstalledSoftwareOperationError`

### Core Services
| Service | File | Implementation |
|---------|------|----------------|
| `InstalledSoftwareService` | `installed_software_service.py` | Registry-based (HKLM + HKCU Uninstall keys), caching, dedup |
| `WingetService` | `winget_service.py` | Wraps `winget.exe` CLI: list/search/install/uninstall/upgrade |
| `WindowsUpdateService` | `windows_update_service.py` | PowerShell Get-HotFix + COM Update Session for check/install |
| `DriverService` | `driver_service.py` | PowerShell Get-WindowsDriver + DISM for list/export |

### ViewModels
| Module | ViewModel | Key Methods |
|--------|-----------|-------------|
| `installed_software/` | `InstalledSoftwareViewModel` | load_software(), set_filter(), refresh() |
| `winget/` | `WingetViewModel` | load_installed(), search(), install(), uninstall(), upgrade(), set_filter() |
| `windows_update/` | `WindowsUpdateViewModel` | load_updates(), check_for_updates(), install_update(), set_filter() |
| `drivers/` | `DriverViewModel` | load_drivers(), export_drivers(), set_filter() |

### Views
| Module | View | Columns | Buttons |
|--------|------|---------|---------|
| `installed_software/` | `InstalledSoftwareView` | Name, Version, Publisher, Install Date | (read-only) |
| `winget/` | `WingetView` | ID, Name, Version, Available, Source | Install, Uninstall, Upgrade |
| `windows_update/` | `WindowsUpdateView` | KB Article, Title, Severity, Status, Date | Install |
| `drivers/` | `DriversView` | Provider, Date, Version, Device Class, INF Name | Export Drivers |

### Module Registration
- Flipped `installed_software`, `winget`, `windows_update`, `drivers` from `PLANNED` to `AVAILABLE`
- Flipped `system_information`, `services`, `startup`, `task_manager` from `PLANNED` to `AVAILABLE`
- Wired view factories for all 4 new modules in bootstrap

### Tests
| File | Tests |
|------|-------|
| `tests/unit/test_installed_software_service.py` | 7 tests: cache, find, none, invalidate, dedup, hive fallback, list |
| `tests/unit/test_installed_software_module.py` | 5 tests: load, filter by name, filter by publisher, empty, refresh |
| `tests/unit/test_winget_service.py` | 8 tests: list, search, install/uninstall/upgrade success/fail, parse |
| `tests/unit/test_winget_module.py` | 6 tests: load, filter by name, filter by id, install, uninstall, upgrade |
| `tests/unit/test_windows_update_service.py` | 7 tests: list, empty, invalid json, install success/fail, parse single/array |
| `tests/unit/test_windows_update_module.py` | 5 tests: load, filter by kb, filter by title, install, check |
| `tests/unit/test_driver_service.py` | 6 tests: list, empty, invalid json, single dict, export success/fail |
| `tests/unit/test_drivers_module.py` | 5 tests: load, filter by provider, filter by device class, empty, export |

## Verification

- **Tests:** 430 passed, 121 skipped (UI), 0 failed
- **Ruff:** `All checks passed!` (all Phase 5 src + tests)
- **Mypy:** `Success: no issues found in 130 source files`
- **Scanned:** No `TODO`, `FIXME`, `HACK`, `NotImplementedError`, `pass`, or placeholder code

## Acceptance Criteria

- [x] Domain models for all four modules
- [x] Core services with mocked infrastructure tests
- [x] ViewModels with load/filter/action logic
- [x] Views with SortableTable, SearchField, ConfirmationDialog
- [x] Module descriptors activated in bootstrap
- [x] View factories wired in bootstrap
- [x] Unit tests with mocked infrastructure
- [x] Ruff clean, mypy clean
- [x] 430 tests passing (no regressions)
