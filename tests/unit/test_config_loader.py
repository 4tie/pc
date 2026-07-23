"""Unit tests for the configuration loader."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from windows_control_center.core.configuration.loader import ConfigLoader
from windows_control_center.core.configuration.schema import AppConfig


@pytest.mark.unit
class TestConfigLoaderLoad:
    def test_returns_defaults_when_file_missing(self, tmp_config_dir: Path) -> None:
        loader = ConfigLoader(config_dir=tmp_config_dir)
        config = loader.load()
        assert isinstance(config, AppConfig)
        assert config == AppConfig()

    def test_loads_valid_config_from_disk(self, tmp_config_dir: Path) -> None:
        data = {"schema_version": 1, "theme": {"mode": "dark"}}
        (tmp_config_dir / "config.json").write_text(json.dumps(data), encoding="utf-8")

        loader = ConfigLoader(config_dir=tmp_config_dir)
        config = loader.load()
        assert config.theme.mode == "dark"

    def test_returns_defaults_on_corrupt_json(self, tmp_config_dir: Path) -> None:
        (tmp_config_dir / "config.json").write_text("{not valid json", encoding="utf-8")

        loader = ConfigLoader(config_dir=tmp_config_dir)
        config = loader.load()
        assert config == AppConfig()

    def test_backs_up_corrupt_json(self, tmp_config_dir: Path) -> None:
        (tmp_config_dir / "config.json").write_text("{bad", encoding="utf-8")
        loader = ConfigLoader(config_dir=tmp_config_dir)
        loader.load()
        assert loader.backup_path.exists()

    def test_returns_defaults_on_schema_validation_failure(
        self, tmp_config_dir: Path
    ) -> None:
        data = {"schema_version": -1}  # violates ge=1
        (tmp_config_dir / "config.json").write_text(json.dumps(data), encoding="utf-8")
        loader = ConfigLoader(config_dir=tmp_config_dir)
        config = loader.load()
        assert config == AppConfig()

    def test_backs_up_schema_invalid_config(self, tmp_config_dir: Path) -> None:
        data = {"schema_version": -1}
        (tmp_config_dir / "config.json").write_text(json.dumps(data), encoding="utf-8")
        loader = ConfigLoader(config_dir=tmp_config_dir)
        loader.load()
        assert loader.backup_path.exists()

    def test_creates_config_directory_if_missing(self, tmp_path: Path) -> None:
        config_dir = tmp_path / "nested" / "config"
        loader = ConfigLoader(config_dir=config_dir)
        loader.load()
        assert config_dir.exists()


@pytest.mark.unit
class TestConfigLoaderSave:
    def test_saves_config_to_disk(self, tmp_config_dir: Path) -> None:
        loader = ConfigLoader(config_dir=tmp_config_dir)
        config = AppConfig()
        loader.save(config)
        assert loader.config_path.exists()

    def test_saved_config_is_valid_json(self, tmp_config_dir: Path) -> None:
        loader = ConfigLoader(config_dir=tmp_config_dir)
        loader.save(AppConfig())
        raw = loader.config_path.read_text(encoding="utf-8")
        data = json.loads(raw)
        assert "schema_version" in data

    def test_round_trip_save_and_load(self, tmp_config_dir: Path) -> None:
        loader = ConfigLoader(config_dir=tmp_config_dir)
        original = AppConfig()
        loader.save(original)
        loaded = loader.load()
        assert loaded == original
