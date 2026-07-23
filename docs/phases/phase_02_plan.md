# Phase 2 Plan — UI/UX Design System and Dashboard Foundation

**Status:** 🔄 In Progress  
**Date:** 2026-07-23  

---

## Objective

Establish a centralized design token system, create a library of reusable widget components, and build a data-driven home dashboard that displays real system metrics.

## Scope

### 1. Design Tokens (`ui/design/tokens.py`)
- `ThemeColors` dataclass with 30+ semantic color fields
- `LIGHT_COLORS` and `DARK_COLORS` palettes
- `Spacing`, `BorderRadius`, `ControlHeight`, `FontSize`, `TableDensity`, `Animation` classes
- `get_colors(mode)` and `risk_color_name(level)` helpers

### 2. Theme System Enhancement (`ui/theme.py`)
- `get_theme_colors(mode)` — returns `ThemeColors` for a mode
- `color_for_risk(level)` — maps risk level to RGB tuple
- `color_for_status(status)` — maps status to RGB tuple
- `apply_theme(mode)` — applies palette to running QApplication

### 3. Reusable Widgets (`ui/widgets/`)
15 components following consistent patterns:
- `PageHeader`, `SectionHeader` — layout structure
- `MetricCard`, `RiskBadge`, `HealthBadge` — data display
- `EmptyState`, `LoadingState`, `ErrorState` — feedback states
- `ConfirmationDialog`, `ProgressDisplay`, `CopyableValue` — interactions
- `KeyValuePanel`, `SettingsRow`, `LastUpdatedIndicator`, `SearchField` — forms/panels

### 4. Table System (`ui/tables/`)
- `SortableTable` — QTableView wrapper with sortable model
- Color-coded foreground for status values
- Accessible names on all controls

### 5. System Info Provider (`core/platform/system_info.py`)
- `CpuInfo`, `MemoryInfo`, `DiskInfo`, `NetworkInfo` dataclasses
- `SystemSnapshot` composite
- `get_cpu_info()`, `get_memory_info()`, `get_disk_info()`, `get_network_info()`, `get_snapshot()`
- `format_bytes()`, `color_for_percent()` helpers

### 6. Home Dashboard (`ui/views/home_view.py`)
- Real-time system metrics (5-second refresh)
- Metric cards for CPU, RAM, Disk, Network
- Key-value panels for detailed system info
- PageHeader with refresh button and last updated timestamp
- QTimer-based periodic refresh

## Acceptance Criteria

- [x] Design tokens centralized in `ui/design/tokens.py`
- [x] Theme system supports runtime switching
- [x] 15 reusable widget components
- [x] Sortable table with status coloring
- [x] System info provider with psutil
- [x] Home dashboard with real data (no fake/placeholder data)
- [x] All widgets have accessible names
- [x] Unit tests for tokens, theme, system info
- [x] UI tests for widgets and table (skipped on headless)
- [x] Ruff clean
- [x] Mypy clean
- [x] 323 total tests passing
