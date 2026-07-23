"""Tweak service — manages system tweaks for power, visuals, and telemetry."""

from __future__ import annotations

from typing import Any

import structlog

from windows_control_center.core.commands.executor import CommandExecutor
from windows_control_center.core.operations.model import (
    OperationResult,
    OperationStatus,
)
from windows_control_center.domain.models.system import SystemTweak

_log: Any = structlog.get_logger(__name__)

_DEFAULT_TIMEOUT_S = 30


class TweakService:
    def __init__(self, executor: CommandExecutor | None = None) -> None:
        self._executor = executor or CommandExecutor()

    def list_tweaks(self) -> list[SystemTweak]:
        tweaks: list[SystemTweak] = []
        tweaks.extend(self._get_power_tweaks())
        tweaks.extend(self._get_visual_tweaks())
        tweaks.extend(self._get_telemetry_tweaks())
        return tweaks

    def apply_tweak(self, tweak: SystemTweak) -> OperationResult:
        _log.info("tweak_apply_requested", tweak_id=tweak.id, name=tweak.name)
        if tweak.id == "power_plan_high":
            return self._run_powercfg("/setactive", "8c5e7fda-e8bf-4a96-9a85-a6e23a8c635c")
        if tweak.id == "power_plan_balanced":
            return self._run_powercfg("/setactive", "381b4222-f694-41f0-9685-ff5bb260df2e")
        if tweak.id == "visual_effects_off":
            return self._set_visual_effects(False)
        if tweak.id == "visual_effects_on":
            return self._set_visual_effects(True)
        if tweak.id == "telemetry_off":
            return self._set_telemetry(0)
        if tweak.id == "telemetry_basic":
            return self._set_telemetry(1)
        return OperationResult(
            operation_id="",
            operation_name="apply_tweak",
            status=OperationStatus.FAILED,
            message=f"Unknown tweak: {tweak.id}",
        )

    def _get_power_tweaks(self) -> list[SystemTweak]:
        result = self._executor.run(
            ["powercfg", "/getactivescheme"],
            timeout_s=_DEFAULT_TIMEOUT_S,
        )
        active = "Unknown"
        if result.exit_code == 0 and result.stdout.strip():
            parts = result.stdout.strip().split()
            if len(parts) >= 1:
                active = parts[0]
        high_guid = "8c5e7fda-e8bf-4a96-9a85-a6e23a8c635c"
        balanced_guid = "381b4222-f694-41f0-9685-ff5bb260df2e"
        return [
            SystemTweak(
                id="power_plan_high",
                name="High Performance Power Plan",
                description="Switch to High Performance power plan",
                category="Power",
                current_value="Active" if active == high_guid else "Inactive",
                recommended_value="Active",
                risk_level="low",
            ),
            SystemTweak(
                id="power_plan_balanced",
                name="Balanced Power Plan",
                description="Switch to Balanced power plan",
                category="Power",
                current_value="Active" if active == balanced_guid else "Inactive",
                recommended_value="Active",
                risk_level="low",
            ),
        ]

    def _get_visual_tweaks(self) -> list[SystemTweak]:
        result = self._executor.run(
            [
                "powershell.exe", "-NoProfile", "-NonInteractive", "-Command",
                "(Get-ItemProperty 'HKCU:\\Software\\Microsoft\\Windows\\"
                "CurrentVersion\\Explorer\\VisualEffects' -Name "
                "'VisualFXSetting' -ErrorAction SilentlyContinue)."
                "VisualFXSetting",
            ],
            timeout_s=_DEFAULT_TIMEOUT_S,
        )
        val = result.stdout.strip() if result.exit_code == 0 else "Unknown"
        return [
            SystemTweak(
                id="visual_effects_off",
                name="Disable Visual Effects",
                description="Turn off visual effects for better performance",
                category="Visual",
                current_value=val,
                recommended_value="2",
                risk_level="low",
            ),
            SystemTweak(
                id="visual_effects_on",
                name="Enable Visual Effects",
                description="Turn on visual effects for better appearance",
                category="Visual",
                current_value=val,
                recommended_value="0",
                risk_level="low",
            ),
        ]

    def _get_telemetry_tweaks(self) -> list[SystemTweak]:
        result = self._executor.run(
            [
                "powershell.exe", "-NoProfile", "-NonInteractive", "-Command",
                "(Get-ItemProperty 'HKLM:\\SOFTWARE\\Policies\\Microsoft\\"
                "Windows\\DataCollection' -Name 'AllowTelemetry' -ErrorAction "
                "SilentlyContinue).AllowTelemetry",
            ],
            timeout_s=_DEFAULT_TIMEOUT_S,
        )
        val = result.stdout.strip() if result.exit_code == 0 else "Not Set"
        return [
            SystemTweak(
                id="telemetry_off",
                name="Disable Telemetry",
                description="Turn off Windows telemetry data collection",
                category="Privacy",
                current_value=val,
                recommended_value="0",
                risk_level="moderate",
            ),
            SystemTweak(
                id="telemetry_basic",
                name="Basic Telemetry",
                description="Set telemetry to basic level",
                category="Privacy",
                current_value=val,
                recommended_value="1",
                risk_level="low",
            ),
        ]

    def _run_powercfg(self, arg1: str, arg2: str) -> OperationResult:
        result = self._executor.run(
            ["powercfg", arg1, arg2],
            timeout_s=_DEFAULT_TIMEOUT_S,
        )
        if result.exit_code == 0:
            return OperationResult(
                operation_id="",
                operation_name="apply_tweak",
                status=OperationStatus.SUCCEEDED,
                message="Power plan changed successfully",
            )
        return OperationResult(
            operation_id="",
            operation_name="apply_tweak",
            status=OperationStatus.FAILED,
            message="Failed to change power plan",
            technical_details=result.stderr,
        )

    def _set_visual_effects(self, enable: bool) -> OperationResult:
        value = "0" if enable else "2"
        result = self._executor.run(
            [
                "powershell.exe", "-NoProfile", "-NonInteractive", "-Command",
                f"Set-ItemProperty 'HKCU:\\Software\\Microsoft\\Windows\\"
                f"CurrentVersion\\Explorer\\VisualEffects' -Name "
                f"'VisualFXSetting' -Value {value}",
            ],
            timeout_s=_DEFAULT_TIMEOUT_S,
        )
        if result.exit_code == 0:
            state = "enabled" if enable else "disabled"
            return OperationResult(
                operation_id="",
                operation_name="apply_tweak",
                status=OperationStatus.SUCCEEDED,
                message=f"Visual effects {state}",
            )
        return OperationResult(
            operation_id="",
            operation_name="apply_tweak",
            status=OperationStatus.FAILED,
            message="Failed to change visual effects",
            technical_details=result.stderr,
        )

    def _set_telemetry(self, level: int) -> OperationResult:
        result = self._executor.run(
            [
                "powershell.exe", "-NoProfile", "-NonInteractive", "-Command",
                f"New-ItemProperty 'HKLM:\\SOFTWARE\\Policies\\Microsoft\\"
                f"Windows\\DataCollection' -Name 'AllowTelemetry' -Value "
                f"{level} -PropertyType DWord -Force",
            ],
            timeout_s=_DEFAULT_TIMEOUT_S,
        )
        if result.exit_code == 0:
            return OperationResult(
                operation_id="",
                operation_name="apply_tweak",
                status=OperationStatus.SUCCEEDED,
                message=f"Telemetry set to level {level}",
            )
        return OperationResult(
            operation_id="",
            operation_name="apply_tweak",
            status=OperationStatus.FAILED,
            message=f"Failed to set telemetry to level {level}",
            technical_details=result.stderr,
        )
