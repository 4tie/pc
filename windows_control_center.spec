# -*- mode: python ; coding: utf-8 -*-
"""PyInstaller spec for Windows Control Center.

Build command:
    py -m PyInstaller windows_control_center.spec

Output: dist/WindowsControlCenter/ (folder) or dist/WindowsControlCenter.exe (onefile)
"""

from __future__ import annotations

import sys
from pathlib import Path

from PyInstaller.utils.hooks import collect_all, collect_dynamic_libs

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
ROOT = Path(SPECPATH)
SRC = ROOT / "src"
RESOURCES = SRC / "windows_control_center" / "resources"

# ---------------------------------------------------------------------------
# Collect PySide6 (Qt DLLs, plugins, translations, data)
# ---------------------------------------------------------------------------
pyside6_binaries, pyside6_datas, pyside6_hiddenimports = collect_all("PySide6")

# ---------------------------------------------------------------------------
# Collect pywin32 DLLs (pywintypes, pythoncom)
# ---------------------------------------------------------------------------
win32_binaries: list[tuple[str, str]] = []
try:
    win32_binaries = collect_dynamic_libs("pywin32")
except Exception:
    pass

# ---------------------------------------------------------------------------
# Hidden imports — modules that PyInstaller cannot detect statically
# ---------------------------------------------------------------------------
hidden_imports = [
    # PySide6 internals
    "PySide6.QtCore",
    "PySide6.QtGui",
    "PySide6.QtWidgets",
    "PySide6.QtSvg",
    "PySide6.QtSvgWidgets",
    # Application entry
    "windows_control_center.__main__",
    # Services that use lazy imports
    "windows_control_center.core.services.cleanup_service",
    "windows_control_center.core.services.tweak_service",
    "windows_control_center.core.services.ollama_service",
    # ViewModels
    "windows_control_center.modules.ai_assistant.viewmodel",
    "windows_control_center.modules.cleanup.viewmodel",
    "windows_control_center.modules.tweaks.viewmodel",
    # Views (imported lazily in bootstrap)
    "windows_control_center.modules.ai_assistant.view",
    "windows_control_center.modules.cleanup.view",
    "windows_control_center.modules.tweaks.view",
    "windows_control_center.modules.installed_software.view",
    "windows_control_center.modules.winget.view",
    "windows_control_center.modules.windows_update.view",
    "windows_control_center.modules.drivers.view",
    "windows_control_center.modules.network.view",
    "windows_control_center.modules.security.view",
    "windows_control_center.modules.registry_editor.view",
    "windows_control_center.modules.backup.view",
    "windows_control_center.modules.services.view",
    "windows_control_center.modules.startup.view",
    "windows_control_center.modules.task_manager.view",
    # Structlog processors
    "structlog.processors",
    "structlog.dev",
    "structlog.stdlib",
    # Pydantic
    "pydantic",
    "pydantic.fields",
    "pydantic.functional_validators",
]

# ---------------------------------------------------------------------------
# Data files — bundled resources
# ---------------------------------------------------------------------------
datas: list[tuple[str, str]] = []
if RESOURCES.exists():
    datas.append((str(RESOURCES), "windows_control_center/resources"))

# ---------------------------------------------------------------------------
# Version info for Windows .exe
# ---------------------------------------------------------------------------
version_info = None
init_file = SRC / "windows_control_center" / "__init__.py"
if sys.platform == "win32" and init_file.exists():
    # Read version from __init__.py
    _version = "0.1.0"
    for line in init_file.read_text(encoding="utf-8").splitlines():
        if line.startswith("__version__"):
            _version = line.split("=")[1].strip().strip('"').strip("'")
            break

    _parts = _version.split(".")
    while len(_parts) < 4:
        _parts.append("0")
    _major, _minor, _patch, _build = (int(p) for p in _parts[:4])

    version_info = {
        "CompanyName": "Windows Control Center",
        "FileDescription": "Windows Control Center",
        "FileVersion": f"{_major}.{_minor}.{_patch}.{_build}",
        "InternalName": "WindowsControlCenter",
        "OriginalFilename": "WindowsControlCenter.exe",
        "ProductName": "Windows Control Center",
        "ProductVersion": f"{_major}.{_minor}.{_patch}.{_build}",
    }

# ---------------------------------------------------------------------------
# Analysis
# ---------------------------------------------------------------------------
a = Analysis(
    [str(SRC / "windows_control_center" / "__main__.py")],
    pathex=[str(SRC)],
    binaries=pyside6_binaries + win32_binaries,
    datas=datas + pyside6_datas,
    hiddenimports=hidden_imports + pyside6_hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        # Exclude test runners and dev-only modules
        "pytest",
        "pytest_cov",
        "ruff",
        "mypy",
        "IPython",
        "jupyter",
    ],
    noarchive=False,
)

# ---------------------------------------------------------------------------
# PYZ — compressed Python archive
# ---------------------------------------------------------------------------
pyz = PYZ(a.pure, a.zipped_data)

# ---------------------------------------------------------------------------
# EXE
# ---------------------------------------------------------------------------
exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="WindowsControlCenter",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,  # GUI application — no console window
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    version=version_info,
    # icon=None,  # Set to "installer/assets/app_icon.ico" when icon is ready
)

# ---------------------------------------------------------------------------
# COLLECT — folder distribution
# ---------------------------------------------------------------------------
coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name="WindowsControlCenter",
)
