# Phase 1 Plan — Application Shell, Navigation, Module Loading, and State Management

**Status:** PLANNED — awaiting `APPROVE PHASE 1`
**Date:** 2026-07-23
**Author:** Principal Architect (AI Agent)

---

## 1. Phase 0 Audit

### 1.1 Verification Results

| Check | Result |
|---|---|
| `pytest tests/unit -m unit -v` | ✅ 174/174 passed (0.44 s) |
| `ruff check src tests` | ✅ All checks passed |
| `mypy src` | ✅ No issues found in 69 source files |

### 1.2 Existing Assets Available for Phase 1

| Asset | Relevant to Phase 1 |
|---|---|
| `app/bootstrap.py` | Startup sequence exists — Phase 1 extends it with Qt-specific steps |
| `app/application.py` | Minimal `WccApplication` stub — Phase 1 adds high-DPI, theme, translations |
| `app/dependency_container.py` | Typed DI container — Phase 1 registers new services here |
| `app/lifecycle.py` | `AppLifecycle` enum — Phase 1 may add new states |
| `core/configuration/schema.py` | `AppConfig` has `ThemeConfig`, `UiConfig` (sidebar_collapsed, start_minimized, etc.) — exactly what Phase 1 needs |
| `core/configuration/loader.py` | Load/save/recover — Phase 1 uses this for persisting window/UI state |
| `modules/registry.py` | `ModuleRegistry` + `ModuleDescriptor` with `AVAILABLE`/`PLANNED`, groups, nav_order — drives all navigation |
| `core/errors/base.py` | Typed error hierarchy — Phase 1 surfaces these in the startup error window and notification system |
| `core/operations/model.py` | `RiskLevel`, `OperationRequest/Result` — Phase 1's task framework builds on this |

### 1.3 Integration Risks

| Risk | Mitigation |
|---|---|
| PySide6 unavailable on Replit Linux | All Qt UI code lives behind the existing Windows-only import guard; unit tests for non-Qt classes run on Linux; UI tests annotated `@pytest.mark.ui` are run only on Windows CI |
| `AppConfig` is frozen (Pydantic) | Window/UI state that changes at runtime (geometry, active module) must live in a separate mutable `AppState` service, not in `AppConfig` |
| Bootstrap currently calls `create_application()` which starts `app.exec()` immediately | Phase 1 will expand `_start_qt()` to create the main window, restore state, and show it before entering the event loop |
| `home` and `settings` are `AVAILABLE` in the registry but have no view implementations | Phase 1 implements `HomeView` and `SettingsView`; `PLANNED` modules get a `PlannedModuleView` |
| Module initialization failure must not crash the app | Each module's view factory is wrapped in a try/except inside the navigation controller; failures produce an error view for that slot only |

---

## 2. New Source Files

### 2.1 Application State (`app/state.py`)

Typed, mutable application state store registered in the DI container.

```
AppState
  active_module_id: str
  sidebar_collapsed: bool
  current_theme: Literal["system", "light", "dark"]
  is_elevated: bool
  advanced_mode: bool
  window_geometry: bytes | None      # QByteArray serialized
  window_state: bytes | None         # QByteArray serialized
  health: AppHealth
  module_health: dict[str, ModuleHealth]
  notifications: list[Notification]
  background_tasks: list[BackgroundTaskRecord]
  last_clean_shutdown: bool
```

`AppState` is NOT a Qt object. It exposes typed getters/setters and emits change notifications via a `StateChanged` event bus (pure Python callbacks — no Qt dependency).

### 2.2 Notification System (`ui/notifications/model.py`, `ui/notifications/service.py`, `ui/notifications/widget.py`)

**Model** (`model.py`):
- `NotificationLevel` enum: `INFO | SUCCESS | WARNING | ERROR | PROGRESS | ACTION_REQUIRED`
- `Notification` dataclass: `id`, `level`, `title`, `message`, `timestamp`, `module_origin`, `correlation_id`, `action_label`, `action_callback`, `auto_dismiss_seconds`, `dismissed`
- `NotificationService` registered in DI: `post()`, `dismiss()`, `dismiss_all()`, `list_active()`, timeout scheduling

**Widget** (`widget.py`) — Qt only:
- `NotificationBanner` — a single notification row with icon, title, message, timestamp, optional action button, close button
- `NotificationStack` — stacked banners in the bottom-right corner, max 4 visible, overflow collapse
- Auto-dismiss via `QTimer`

### 2.3 Background Task System (`ui/tasks/model.py`, `ui/tasks/service.py`, `ui/tasks/widget.py`)

**Model** (`model.py`):
- `TaskStatus` enum: `PENDING | RUNNING | SUCCEEDED | FAILED | CANCELLED`
- `BackgroundTaskRecord` dataclass: `task_id`, `name`, `module`, `status`, `progress_pct`, `start_time`, `error_detail`, `supports_cancel`
- `TaskService` registered in DI: `submit()`, `cancel()`, `list_active()`, `list_all()`

**Widget** (`widget.py`) — Qt only:
- `TaskStatusBar` — shows count of running tasks in the status bar; clicking opens the task drawer
- `TaskDrawer` — slide-in panel listing all tasks with progress bars and cancel buttons

### 2.4 Navigation (`ui/navigation/model.py`, `ui/navigation/controller.py`, `ui/navigation/sidebar.py`)

**Controller** (`controller.py`):
- Reads `ModuleRegistry` from DI container
- Groups modules by `nav_group`
- Tracks active module; exposes `navigate_to(module_id)` — lazy-creates view on first visit
- On `ModuleAvailability.PLANNED`: returns `PlannedModuleView`
- On view factory exception: logs error, returns `ErrorModuleView`

**Sidebar** (`sidebar.py`) — Qt only:
- `NavigationSidebar(QWidget)`: icon + label list; collapses to icon-only; tooltips in collapsed state
- Keyboard navigation (up/down arrow, Enter)
- `sidebar_collapsed` state persists via `AppState` → `AppConfig` write

### 2.5 Views (`ui/views/`)

| View | Description |
|---|---|
| `home_view.py` | `HomeView` — application name, version, quick-stats placeholder (no fake data), link to Settings |
| `planned_module_view.py` | `PlannedModuleView` — name, "Scheduled for a later implementation phase", required phase, no action buttons |
| `error_module_view.py` | `ErrorModuleView` — shown when a module's view factory raises; includes correlation ID |
| `settings_view.py` | `SettingsView` — theme selector, start-minimized toggle, confirm-exit toggle, language label, log level (advanced), open-logs-dir button, reset-UI-layout button, version info |

### 2.6 Main Window (`ui/main_window.py`)

`MainWindow(QMainWindow)`:
- Custom header bar (app title, optional breadcrumb, window-control hint area)
- Left sidebar (`NavigationSidebar`)
- Central stacked widget (page content)
- Optional right panel (hidden by default, Phase 3+ uses it)
- Bottom status bar (`TaskStatusBar` + connection indicators)
- Global notification area (`NotificationStack`)
- Minimum size: 900 × 600
- `closeEvent` → checks active tasks, prompts if `confirm_exit_with_active_tasks=True`

### 2.7 Startup Error Window (`ui/startup_error_window.py`)

Standalone `QDialog` shown before the main window if startup fails:
- Clear explanation
- Correlation ID (copyable)
- Open logs folder button
- Copy diagnostic info button
- Exit application button

### 2.8 Bootstrap Extensions (`app/bootstrap.py` — minimal additions)

Expand `_start_qt()`:
1. Apply high-DPI attributes (before `WccApplication()`)
2. Load translations (stub — locale detection only in Phase 1)
3. Apply initial theme from config
4. Create `AppState` and register in DI
5. Register `NotificationService` and `TaskService`
6. Detect crash marker (`.crash_marker`) → set `AppState.last_clean_shutdown = False`
7. Write crash marker
8. Create `MainWindow`
9. Restore window geometry + state from `AppState`
10. Show window (or minimized if `start_minimized=True`)
11. Enter event loop (`app.exec()`)
12. On return: persist UI state, flush logs, delete crash marker

### 2.9 Persistent UI State (`app/ui_state.py`)

`UiStateManager` — reads/writes a separate `ui_state.json` beside `config.json`:
```
{
  "active_module_id": "home",
  "sidebar_collapsed": false,
  "window_geometry": "<base64>",
  "window_state": "<base64>"
}
```
Validated with Pydantic; corrupt file resets to defaults (same recovery pattern as `ConfigLoader`).

---

## 3. Modified Existing Files

| File | Change |
|---|---|
| `app/application.py` | Add high-DPI setup, theme application, translation init |
| `app/bootstrap.py` | Expand `_start_qt()` per Section 2.8 above; no structural changes |
| `app/lifecycle.py` | Add `UI_STATE_RESTORED`, `WINDOW_SHOWN` lifecycle states |
| `core/configuration/schema.py` | No changes — existing `ThemeConfig`, `UiConfig` are sufficient |
| `modules/registry.py` | No changes |

---

## 4. New `src/` Directory Structure

```
src/windows_control_center/
├── app/
│   ├── state.py                    NEW — mutable AppState + AppHealth + ModuleHealth
│   ├── ui_state.py                 NEW — UiStateManager (persist/restore window state)
│   └── (existing files unchanged)
├── ui/                             NEW package
│   ├── __init__.py
│   ├── main_window.py              NEW — MainWindow(QMainWindow)
│   ├── startup_error_window.py     NEW — StartupErrorWindow(QDialog)
│   ├── theme.py                    NEW — apply_theme(), ThemeMode enum
│   ├── navigation/
│   │   ├── __init__.py
│   │   ├── controller.py           NEW — NavigationController (pure Python)
│   │   └── sidebar.py              NEW — NavigationSidebar(QWidget)
│   ├── notifications/
│   │   ├── __init__.py
│   │   ├── model.py                NEW — Notification, NotificationService (pure Python)
│   │   └── widget.py               NEW — NotificationBanner, NotificationStack (Qt)
│   ├── tasks/
│   │   ├── __init__.py
│   │   ├── model.py                NEW — BackgroundTaskRecord, TaskService (pure Python)
│   │   └── widget.py               NEW — TaskStatusBar, TaskDrawer (Qt)
│   └── views/
│       ├── __init__.py
│       ├── home_view.py            NEW — HomeView(QWidget)
│       ├── planned_module_view.py  NEW — PlannedModuleView(QWidget)
│       ├── error_module_view.py    NEW — ErrorModuleView(QWidget)
│       └── settings_view.py       NEW — SettingsView(QWidget)
```

---

## 5. New Tests

### 5.1 Unit Tests (run on Replit Linux, no Qt required)

| File | Covers |
|---|---|
| `tests/unit/test_app_state.py` | AppState fields, getters, setters, health tracking |
| `tests/unit/test_notification_model.py` | Notification creation, auto-dismiss logic, NotificationService |
| `tests/unit/test_task_model.py` | BackgroundTaskRecord, TaskService submit/cancel/list |
| `tests/unit/test_navigation_controller.py` | Module grouping, navigate_to, PLANNED fallback, error isolation |
| `tests/unit/test_ui_state_manager.py` | Load/save/corrupt-recovery of ui_state.json |

### 5.2 UI Tests (require Qt — run on Windows CI; `@pytest.mark.ui`)

| File | Covers |
|---|---|
| `tests/ui/test_main_window.py` | Window creation, minimum size, close event |
| `tests/ui/test_navigation.py` | Sidebar render, selection, collapse, keyboard nav, tooltips |
| `tests/ui/test_notifications_widget.py` | Notification display, auto-dismiss, action button |
| `tests/ui/test_task_widget.py` | TaskStatusBar count, TaskDrawer open |
| `tests/ui/test_settings_view.py` | Theme selector, toggles, version display, persistence |
| `tests/ui/test_startup_error_window.py` | Error display, copy button, exit button |
| `tests/ui/test_module_views.py` | PlannedModuleView content, ErrorModuleView correlation ID |
| `tests/ui/test_shutdown.py` | Clean shutdown, active-task confirmation, crash marker lifecycle |

---

## 6. Quality Gate (must pass before Phase 1 is reported complete)

1. `pytest tests/unit -m unit` — all existing (174) + new unit tests pass
2. `pytest tests/ui -m ui` — all UI tests pass (Windows CI; results included in phase report)
3. `ruff check src tests` — no issues
4. `mypy src` — no issues
5. No `TODO`, `FIXME`, `HACK`, `NotImplementedError` in reachable paths
6. No fake data in production code paths
7. No nonfunctional UI controls
8. `docs/PROGRESS.md` updated (Phase 1 → ✅ Complete)
9. `docs/phases/phase_01_report.md` written

---

## 7. Out of Scope for Phase 1

- Any real system data (CPU, memory, services, processes) — Phase 3+
- Module-specific settings — Phase 3+
- Right panel contents — Phase 3+
- Actual locale/translation files — Phase 1 only wires the selector UI
- AI assistant — Phase 8
