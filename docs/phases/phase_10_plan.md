# Phase 10 Plan — Packaging, Installer, CI/CD

**Status:** 🔄 In Progress
**Date:** 2026-07-23

---

## Objective

Make the application distributable: build a standalone `.exe` via PyInstaller, create a Windows installer via Inno Setup, and establish GitHub Actions CI/CD pipelines for automated testing, building, and release.

## Scope

### 1. PyInstaller Spec (`windows_control_center.spec`)

Create a PyInstaller spec file that produces a single-folder or one-file distribution. Must handle:
- PySide6: collect all Qt plugins, platforms, styles, translations, and DLLs
- pywin32: include Pythonwin, pywintypes312.dll, win32api, win32con
- psutil: C extension DLLs
- structlog, pydantic: pure Python, auto-collected
- `src/windows_control_center/resources/` bundled as data
- Hidden imports for PySide6 internals (`PySide6.QtWidgets`, `PySide6.QtCore`, etc.)
- Windows version info embedded in the .exe (via `version_info` parameter)
- Icon: use a placeholder icon or skip if none exists yet

### 2. Inno Setup Script (`installer/wcc_setup.iss`)

Create an Inno Setup script for a professional Windows installer:
- Application metadata: name, version, publisher, URL
- Install directory: `%LOCALAPPDATA%\WindowsControlCenter` (per-user, no admin required)
- Start Menu shortcut + optional desktop shortcut
- Uninstaller with proper registry cleanup
- Windows 10 22H2 minimum version check
- UAC elevation for system-wide install option
- Custom install mode selection (per-user vs all-users)
- License display (if LICENSE file exists)

### 3. Build Scripts

- `scripts/windows/build.bat` — Build .exe via PyInstaller (calls `py -m PyInstaller windows_control_center.spec`)
- `scripts/windows/build_installer.bat` — Run Inno Setup compiler (`iscc.exe installer/wcc_setup.iss`)
- `scripts/windows/build_full.bat` — Build .exe + installer in sequence
- `scripts/development/bump_version.sh` / `scripts/windows/bump_version.bat` — Bump version in `__init__.py` and `pyproject.toml`

### 4. Version Management

- `__init__.py` has `__version__ = "0.1.0"` — single source of truth
- `pyproject.toml` has `version = "0.1.0"` — must stay in sync
- Bump script: reads current version, accepts major/minor/patch argument, updates both files
- PyInstaller spec reads version from `__init__.py` for Windows version info

### 5. GitHub Actions — Build Pipeline

Update existing `ci.yml` or create new `build.yml`:
- Triggered on push to `main`, PRs to `main`, and version tags (`v*`)
- Lint + type-check (existing, keep as-is)
- Unit tests Ubuntu + Windows (existing, keep as-is)
- **New job:** Build .exe on Windows (run PyInstaller, upload artifact)
- **New job:** Run integration tests after build

### 6. GitHub Actions — Release Pipeline

Create `release.yml`:
- Triggered on tag push matching `v*`
- Build .exe on Windows
- Build installer via Inno Setup on Windows
- Create GitHub Release with attached .exe and installer .exe
- Draft release notes from commit history

### 7. Installer Resources

Create `installer/` directory with:
- `wcc_setup.iss` — Inno Setup script
- `assets/app_icon.ico` — placeholder icon (can be a simple generated icon)
- `LICENSE` — placeholder license file for installer display

---

## Acceptance Criteria

- [ ] `py -m PyInstaller windows_control_center.spec` produces a working .exe in `dist/`
- [ ] Inno Setup script compiles without errors (requires Inno Setup installed)
- [ ] Build scripts are executable and documented
- [ ] Version bump script works correctly
- [ ] GitHub Actions CI workflow runs lint + tests on PRs
- [ ] GitHub Actions build job produces .exe artifact
- [ ] GitHub Actions release job creates GitHub Release with binaries
- [ ] All existing tests still pass (no regressions)
- [ ] Ruff clean, mypy clean
- [ ] Phase 10 report written

---

## Files to Create/Modify

```
NEW  windows_control_center.spec           (PyInstaller spec)
NEW  installer/wcc_setup.iss               (Inno Setup script)
NEW  installer/assets/app_icon.ico         (placeholder icon)
NEW  installer/LICENSE                     (placeholder license)
NEW  scripts/windows/build.bat             (build .exe)
NEW  scripts/windows/build_installer.bat   (build installer)
NEW  scripts/windows/build_full.bat        (build all)
NEW  scripts/windows/bump_version.bat      (version bump)
NEW  scripts/development/bump_version.sh   (version bump)
NEW  .github/workflows/release.yml         (release pipeline)
EDIT .github/workflows/ci.yml              (add build job)
```
