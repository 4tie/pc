"""Root test configuration — shared fixtures for all test categories."""

from __future__ import annotations

import os
import tempfile
from pathlib import Path

import pytest


@pytest.fixture
def tmp_dir() -> Path:
    """Return a temporary directory that is cleaned up after the test."""
    with tempfile.TemporaryDirectory(prefix="wcc_test_") as d:
        return Path(d)


@pytest.fixture
def tmp_config_dir(tmp_dir: Path) -> Path:
    """Return a temporary config directory with a minimal default config."""
    config_dir = tmp_dir / "config"
    config_dir.mkdir()
    config_file = config_dir / "config.json"
    config_file.write_text('{"schema_version": 1}')
    return config_dir


@pytest.fixture
def tmp_log_dir(tmp_dir: Path) -> Path:
    """Return a temporary log directory."""
    log_dir = tmp_dir / "logs"
    log_dir.mkdir()
    return log_dir


@pytest.fixture(autouse=True)
def _set_tmpdir(monkeypatch: pytest.MonkeyPatch) -> None:
    """Ensure TMPDIR/TMP/TEMP point to the opencode temp dir on Windows."""
    target = os.environ.get(
        "WCC_TEST_TMPDIR",
        r"C:\Users\M4tie\AppData\Local\Temp\opencode",
    )
    if os.path.isdir(target):
        monkeypatch.setenv("TMPDIR", target)
        monkeypatch.setenv("TMP", target)
        monkeypatch.setenv("TEMP", target)
