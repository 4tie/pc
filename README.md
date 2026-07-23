# Windows Control Center

A professional Windows desktop system management application built with PySide6 (Qt Widgets).

## Features

- **System Information** — Real-time CPU, RAM, disk, and network metrics
- **Services** — View, start, and stop Windows services
- **Startup Apps** — Manage startup applications
- **Task Manager** — View and terminate processes
- **Installed Software** — Browse installed applications
- **Winget** — Package manager integration
- **Windows Update** — Check and install updates
- **Drivers** — View and export driver information
- **Registry Editor** — Browse and edit the Windows registry
- **Cleanup** — Clean temp files, prefetch, and recycle bin
- **Security** — Windows Defender and firewall status
- **Network** — Adapter information, DNS flush, TCP/IP reset
- **Backup** — Create and restore system restore points
- **Tweaks** — Power plans, visual effects, telemetry settings
- **AI Assistant** — Local chat powered by Ollama

## Requirements

- Windows 10 22H2 or later
- Python 3.11+

## Installation

```bash
pip install -e ".[dev,windows]"
```

## Running

```bash
python -m windows_control_center
```

## Building

```bash
# Build .exe
scripts\windows\build.bat

# Build installer (requires Inno Setup)
scripts\windows\build_installer.bat

# Full build
scripts\windows\build_full.bat
```

## Development

```bash
# Install dev dependencies
pip install -e ".[dev,ui]"

# Run tests
pytest tests/

# Lint
ruff check src tests

# Type check
mypy src
```

## Architecture

```
UI (PySide6 widgets)
  ↓ signals/slots only
ViewModel (state, validation, async coordination)
  ↓ typed service calls
Application/Service (use cases)
  ↓ typed adapter calls
Infrastructure (Windows APIs, PowerShell, registry)
  ↓
Domain (models, enums, value objects)
```

## License

MIT
