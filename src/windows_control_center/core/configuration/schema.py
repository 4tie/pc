"""Typed configuration schema for Windows Control Center.

All configuration is validated on load via Pydantic. The schema_version field
enables safe migration of persisted user configurations across releases.

Never store secrets, tokens, or API keys in this configuration.
"""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class LoggingConfig(BaseModel):
    """Logging subsystem configuration."""

    model_config = ConfigDict(frozen=True)

    level: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] = "INFO"
    max_bytes: int = Field(default=10_485_760, ge=65_536)  # 10 MB default
    backup_count: int = Field(default=5, ge=1, le=50)
    development_mode: bool = False


class ThemeConfig(BaseModel):
    """Visual theme configuration."""

    model_config = ConfigDict(frozen=True)

    mode: Literal["system", "light", "dark"] = "system"


class UiConfig(BaseModel):
    """User interface preferences."""

    model_config = ConfigDict(frozen=True)

    start_minimized: bool = False
    confirm_exit_with_active_tasks: bool = True
    sidebar_collapsed: bool = False
    language: str = "en"


class FeatureFlagsConfig(BaseModel):
    """Feature flag overrides for opt-in functionality."""

    model_config = ConfigDict(frozen=True)

    ai_assistant_enabled: bool = False
    advanced_mode_enabled: bool = False


class AdvancedModeConfig(BaseModel):
    """Settings that are only accessible in advanced mode."""

    model_config = ConfigDict(frozen=True)

    enable_critical_operations: bool = False


class AppConfig(BaseModel):
    """Root application configuration.

    schema_version must be incremented whenever a breaking change is made
    to the persisted structure. The loader uses this value to apply migrations.
    """

    model_config = ConfigDict(frozen=True)

    schema_version: int = Field(default=1, ge=1)
    logging: LoggingConfig = Field(default_factory=LoggingConfig)
    theme: ThemeConfig = Field(default_factory=ThemeConfig)
    ui: UiConfig = Field(default_factory=UiConfig)
    feature_flags: FeatureFlagsConfig = Field(default_factory=FeatureFlagsConfig)
    advanced_mode: AdvancedModeConfig = Field(default_factory=AdvancedModeConfig)
