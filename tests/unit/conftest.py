"""Shared pytest fixtures for unit tests."""

from __future__ import annotations

from pathlib import Path

import pytest


@pytest.fixture
def tmp_dir(tmp_path: Path) -> Path:
    """Return a fresh temporary directory for each test."""
    return tmp_path


@pytest.fixture
def tmp_config_dir(tmp_path: Path) -> Path:
    """Return a temporary directory suitable for configuration files."""
    config_dir = tmp_path / "config"
    config_dir.mkdir()
    return config_dir


@pytest.fixture
def tmp_log_dir(tmp_path: Path) -> Path:
    """Return a temporary directory suitable for log files."""
    log_dir = tmp_path / "logs"
    log_dir.mkdir()
    return log_dir
