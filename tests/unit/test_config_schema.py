"""Unit tests for the typed configuration schema."""

from __future__ import annotations

import pytest
from pydantic import ValidationError as PydanticValidationError

from windows_control_center.core.configuration.schema import (
    AppConfig,
    FeatureFlagsConfig,
    LoggingConfig,
    ThemeConfig,
    UiConfig,
)


@pytest.mark.unit
class TestLoggingConfig:
    def test_default_level_is_info(self) -> None:
        cfg = LoggingConfig()
        assert cfg.level == "INFO"

    def test_accepts_valid_levels(self) -> None:
        for level in ("DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"):
            cfg = LoggingConfig(level=level)  # type: ignore[arg-type]
            assert cfg.level == level

    def test_rejects_invalid_level(self) -> None:
        with pytest.raises(PydanticValidationError):
            LoggingConfig(level="VERBOSE")  # type: ignore[arg-type]

    def test_max_bytes_minimum_enforced(self) -> None:
        with pytest.raises(PydanticValidationError):
            LoggingConfig(max_bytes=100)  # below 65536

    def test_backup_count_minimum_enforced(self) -> None:
        with pytest.raises(PydanticValidationError):
            LoggingConfig(backup_count=0)

    def test_backup_count_maximum_enforced(self) -> None:
        with pytest.raises(PydanticValidationError):
            LoggingConfig(backup_count=51)

    def test_is_frozen(self) -> None:
        from pydantic import ValidationError as PydanticError
        cfg = LoggingConfig()
        with pytest.raises(PydanticError):
            cfg.level = "DEBUG"  # type: ignore[misc]


@pytest.mark.unit
class TestThemeConfig:
    def test_default_mode_is_system(self) -> None:
        assert ThemeConfig().mode == "system"

    def test_accepts_light_and_dark(self) -> None:
        assert ThemeConfig(mode="light").mode == "light"
        assert ThemeConfig(mode="dark").mode == "dark"

    def test_rejects_unknown_mode(self) -> None:
        with pytest.raises(PydanticValidationError):
            ThemeConfig(mode="solarized")  # type: ignore[arg-type]


@pytest.mark.unit
class TestUiConfig:
    def test_defaults(self) -> None:
        cfg = UiConfig()
        assert cfg.start_minimized is False
        assert cfg.confirm_exit_with_active_tasks is True
        assert cfg.sidebar_collapsed is False
        assert cfg.language == "en"


@pytest.mark.unit
class TestFeatureFlagsConfig:
    def test_defaults_all_disabled(self) -> None:
        cfg = FeatureFlagsConfig()
        assert cfg.ai_assistant_enabled is False
        assert cfg.advanced_mode_enabled is False


@pytest.mark.unit
class TestAppConfig:
    def test_default_schema_version_is_1(self) -> None:
        assert AppConfig().schema_version == 1

    def test_schema_version_minimum_enforced(self) -> None:
        with pytest.raises(PydanticValidationError):
            AppConfig(schema_version=0)

    def test_nested_defaults_are_populated(self) -> None:
        cfg = AppConfig()
        assert isinstance(cfg.logging, LoggingConfig)
        assert isinstance(cfg.theme, ThemeConfig)
        assert isinstance(cfg.ui, UiConfig)
        assert isinstance(cfg.feature_flags, FeatureFlagsConfig)

    def test_can_be_constructed_from_dict(self) -> None:
        data = {
            "schema_version": 1,
            "theme": {"mode": "dark"},
            "ui": {"start_minimized": True},
        }
        cfg = AppConfig.model_validate(data)
        assert cfg.theme.mode == "dark"
        assert cfg.ui.start_minimized is True

    def test_round_trips_through_model_dump(self) -> None:
        original = AppConfig()
        dumped = original.model_dump()
        restored = AppConfig.model_validate(dumped)
        assert restored == original

    def test_is_frozen(self) -> None:
        from pydantic import ValidationError as PydanticError
        cfg = AppConfig()
        with pytest.raises(PydanticError):
            cfg.schema_version = 99  # type: ignore[misc]
