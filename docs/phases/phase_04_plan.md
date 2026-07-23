# Phase 4 Plan — Services, Startup Applications, Task Manager

**Status:** 🔄 In Progress  
**Date:** 2026-07-23  

---

## Objective

Build the UI layer for three core Windows management modules: Services, Startup Applications, and Task Manager — each with proper ViewModel, view, and integration with the existing infrastructure services.

## Scope

### 1. Services Module (`modules/services/`)
- `ServicesViewModel` — list/start/stop services via WindowsServiceManager
- `ServicesView` — SortableTable with search, start/stop buttons, status badges
- Risk level: MODERATE for start/stop operations

### 2. Startup Module (`modules/startup/`)
- `StartupViewModel` — list/enable/disable startup items
- `StartupView` — SortableTable with toggle, location badges
- Risk level: MODERATE for enable/disable

### 3. Task Manager Module (`modules/task_manager/`)
- `TaskManagerViewModel` — list/terminate processes via ProcessService
- `TaskManagerView` — SortableTable with search, terminate button, CPU/memory display
- Risk level: HIGH for terminate

### 4. Module Registration
- Register all three modules in the module system

## Acceptance Criteria

- [x] Services module with list/start/stop UI
- [x] Startup module with list/enable/disable UI
- [x] Task Manager module with list/terminate UI
- [x] All views use SortableTable and design tokens
- [x] Confirmation dialogs for state-changing operations
- [x] Unit tests with mocked infrastructure
- [x] Ruff clean, mypy clean
