# Windows Control Center

A production-quality, modular Windows desktop application built with Python 3.11 and PySide6.

## Project Overview

Windows Control Center provides professional system management tools for Windows 10 22H2 and supported Windows 11 versions, including: system information, process management, services management, startup management, installed software management, Winget integration, Windows Update, driver inspection, registry tools, cleanup, security status, networking, backups, system tweaks, optimization profiles, and a local AI assistant.

**This is not a prototype.** It is built to production engineering standards with full type safety, structured logging, MVVM architecture, dependency injection, and comprehensive tests.

## Technology Stack

- Python 3.11 (target: Windows 10 22H2 / Windows 11)
- PySide6 6.7 — Qt Widgets (no QML)
- Pydantic 2.7 — typed configuration and domain models
- structlog 24.x — structured logging with redaction
- psutil — cross-platform process/system info (supplemented by Windows APIs)
- pywin32 — Windows API integration (Windows only)
- pytest + pytest-qt — testing
- Ruff — linting and formatting
- mypy (strict) — type checking

## Repository Structure

```
src/windows_control_center/   Source package (src-layout)
tests/                        Test suite
docs/                         Architecture, phase plans, ADRs
scripts/                      Development and build scripts
config/                       Default configuration
.github/workflows/            CI/CD
```

## Development Commands

```bash
# Install development dependencies
pip install -e ".[dev]"

# Run linter
ruff check src tests

# Run type checker
mypy src

# Run unit tests
pytest tests/unit -m unit -v

# Run tests with coverage
pytest --cov=windows_control_center --cov-report=html

# Run the application (Windows only for full functionality)
python -m windows_control_center
```

## Phase Status

See `docs/PROGRESS.md` for the current implementation status.

## User Preferences

- Use `from __future__ import annotations` in all source files.
- All public functions and methods must have type annotations.
- Line length: 100 characters.
- Follow the layer boundary rules in `AGENTS.md` strictly.
- Never use fake or mocked data in production code paths.
