"""System deployment service — manages Windows system preparation actions."""

from __future__ import annotations

from typing import Any

import structlog

from windows_control_center.core.commands.powershell import PowerShellService
from windows_control_center.core.operations.model import RiskLevel
from windows_control_center.domain.models.deployment import (
    DeploymentAction,
    DeploymentActionResult,
    DeploymentStatus,
)

_log: Any = structlog.get_logger(__name__)

_DEFAULT_TIMEOUT_S = 120


class SystemDeploymentService:
    """Service for executing system deployment and preparation actions."""

    def __init__(self, powershell: PowerShellService | None = None) -> None:
        self._powershell = powershell or PowerShellService()

    def list_actions(self) -> list[DeploymentAction]:
        """Return all available deployment actions."""
        return [
            DeploymentAction(
                id="remove_bloatware",
                name="Remove Pre-Installed Bloatware",
                description=(
                    "Remove consumer apps (Xbox, Bing, Solitaire, Zune, Skype, etc.) "
                    "for current user and prevent provisioning for new users."
                ),
                risk_level=RiskLevel.MODERATE,
                category="System",
                estimated_duration="2 minutes",
            ),
            DeploymentAction(
                id="disable_telemetry",
                name="Disable Telemetry and Data Collection",
                description=(
                    "Disable Windows telemetry, Wi-Fi Sense, "
                    "and Bing search suggestions via registry."
                ),
                risk_level=RiskLevel.MODERATE,
                category="Privacy",
                estimated_duration="30 seconds",
            ),
            DeploymentAction(
                id="disable_background_services",
                name="Disable Background Services",
                description=(
                    "Stop and disable telemetry and superfetch services "
                    "(DiagTrack, dmwappushservice, SysMain) to free CPU cycles."
                ),
                risk_level=RiskLevel.MODERATE,
                category="Performance",
                estimated_duration="30 seconds",
            ),
            DeploymentAction(
                id="remove_onedrive",
                name="Remove OneDrive",
                description=(
                    "Uninstall OneDrive completely to prevent sync interference "
                    "with Git repositories and virtual environments."
                ),
                risk_level=RiskLevel.HIGH,
                category="System",
                estimated_duration="1 minute",
            ),
            DeploymentAction(
                id="block_windows_update",
                name="Block Windows Update",
                description=(
                    "Stop and disable Windows Update service to prevent "
                    "automatic updates from consuming bandwidth and CPU."
                ),
                risk_level=RiskLevel.HIGH,
                category="System",
                estimated_duration="30 seconds",
            ),
            DeploymentAction(
                id="setup_coding_environment",
                name="Setup Coding Environment",
                description=(
                    "Create a clean developer workspace with custom name, "
                    "set environment variables, and configure directory structure."
                ),
                risk_level=RiskLevel.MODERATE,
                category="Development",
                estimated_duration="1 minute",
            ),
        ]

    def execute_action(
        self, action_id: str, environment_name: str = "Dev"
    ) -> DeploymentActionResult:
        """Execute a deployment action by ID."""
        _log.info("deployment_action_executing", action_id=action_id)

        if action_id == "remove_bloatware":
            return self._remove_bloatware()
        if action_id == "disable_telemetry":
            return self._disable_telemetry()
        if action_id == "disable_background_services":
            return self._disable_background_services()
        if action_id == "remove_onedrive":
            return self._remove_onedrive()
        if action_id == "block_windows_update":
            return self._block_windows_update()
        if action_id == "setup_coding_environment":
            return self._setup_coding_environment(environment_name)

        return DeploymentActionResult(
            action_id=action_id,
            status=DeploymentStatus.FAILED,
            message=f"Unknown action ID: {action_id}",
            technical_details="Action not found in service",
        )

    def _remove_bloatware(self) -> DeploymentActionResult:
        """Remove consumer apps via Get-AppxPackage and Remove-AppxProvisionedPackage."""
        script = """
$bloatware = @(
    "*Bing*", "*Zune*", "*Xbox*", "*Solitaire*", "*Skype*", "*OfficeHub*",
    "*GetStarted*", "*3DBuilder*", "*MixedReality*", "*YourPhone*", "*FeedbackHub*",
    "*Maps*", "*People*", "*Cortana*", "*Weather*", "*GetHelp*", "*OneNote*"
)

$removed = 0
$failed = 0

foreach ($app in $bloatware) {
    # Remove for current user
    Get-AppxPackage -AllUsers -Name $app -ErrorAction SilentlyContinue |
        Remove-AppxPackage -AllUsers -ErrorAction SilentlyContinue
    if ($?) { $removed++ } else { $failed++ }

    # Prevent re-install on new user creation
    Get-AppxProvisionedPackage -Online -ErrorAction SilentlyContinue |
        Where-Object DisplayName -like $app |
        Remove-AppxProvisionedPackage -Online -ErrorAction SilentlyContinue
}

Write-Output "Removed $removed app packages, $failed failed"
"""
        result = self._powershell.run_command(script.strip(), timeout_s=_DEFAULT_TIMEOUT_S)

        if result.exit_code == 0:
            return DeploymentActionResult(
                action_id="remove_bloatware",
                status=DeploymentStatus.COMPLETED,
                message="Bloatware removal completed successfully",
                technical_details=result.stdout,
                duration_ms=result.duration_ms,
            )
        return DeploymentActionResult(
            action_id="remove_bloatware",
            status=DeploymentStatus.FAILED,
            message="Bloatware removal failed",
            technical_details=result.stderr,
            duration_ms=result.duration_ms,
        )

    def _disable_telemetry(self) -> DeploymentActionResult:
        """Disable telemetry, Wi-Fi Sense, and Bing search via registry."""
        script = """
# Disable Telemetry
reg add "HKLM\\SOFTWARE\\Policies\\Microsoft\\Windows\\DataCollection" `
    /v AllowTelemetry /t REG_DWORD /d 0 /f

# Disable Wi-Fi Sense
reg add "HKLM\\SOFTWARE\\Microsoft\\WcmSvc\\wifinetworkmanager\\config" `
    /v AutoConnectAllowedOEM /t REG_DWORD /d 0 /f

# Disable Bing Search in Start Menu
reg add "HKCU\\SOFTWARE\\Policies\\Microsoft\\Windows\\Explorer" `
    /v DisableSearchBoxSuggestions /t REG_DWORD /d 1 /f

Write-Output "Telemetry disabled successfully"
"""
        result = self._powershell.run_command(script.strip(), timeout_s=_DEFAULT_TIMEOUT_S)

        if result.exit_code == 0:
            return DeploymentActionResult(
                action_id="disable_telemetry",
                status=DeploymentStatus.COMPLETED,
                message="Telemetry and data collection disabled",
                technical_details=result.stdout,
                duration_ms=result.duration_ms,
            )
        return DeploymentActionResult(
            action_id="disable_telemetry",
            status=DeploymentStatus.FAILED,
            message="Failed to disable telemetry",
            technical_details=result.stderr,
            duration_ms=result.duration_ms,
        )

    def _disable_background_services(self) -> DeploymentActionResult:
        """Stop and disable DiagTrack, dmwappushservice, and SysMain services."""
        script = """
$services = @("DiagTrack", "dmwappushservice", "SysMain")

$stopped = 0
$failed = 0

foreach ($service in $services) {
    Stop-Service -Name $service -Force -ErrorAction SilentlyContinue
    Set-Service -Name $service -StartupType Disabled `
        -ErrorAction SilentlyContinue
    if ($?) { $stopped++ } else { $failed++ }
}

Write-Output "Stopped and disabled $stopped services, $failed failed"
"""
        result = self._powershell.run_command(script.strip(), timeout_s=_DEFAULT_TIMEOUT_S)

        if result.exit_code == 0:
            return DeploymentActionResult(
                action_id="disable_background_services",
                status=DeploymentStatus.COMPLETED,
                message="Background services disabled",
                technical_details=result.stdout,
                duration_ms=result.duration_ms,
            )
        return DeploymentActionResult(
            action_id="disable_background_services",
            status=DeploymentStatus.FAILED,
            message="Failed to disable background services",
            technical_details=result.stderr,
            duration_ms=result.duration_ms,
        )

    def _remove_onedrive(self) -> DeploymentActionResult:
        """Kill OneDrive process and uninstall via OneDriveSetup.exe."""
        script = """
# Kill OneDrive process
taskkill /f /im OneDrive.exe -ErrorAction SilentlyContinue

# Uninstall OneDrive
%SystemRoot%\\SysWOW64\\OneDriveSetup.exe /uninstall

Write-Output "OneDrive removal initiated"
"""
        result = self._powershell.run_command(script.strip(), timeout_s=_DEFAULT_TIMEOUT_S)

        if result.exit_code == 0:
            return DeploymentActionResult(
                action_id="remove_onedrive",
                status=DeploymentStatus.COMPLETED,
                message="OneDrive removal initiated",
                technical_details=result.stdout,
                duration_ms=result.duration_ms,
            )
        return DeploymentActionResult(
            action_id="remove_onedrive",
            status=DeploymentStatus.FAILED,
            message="Failed to remove OneDrive",
            technical_details=result.stderr,
            duration_ms=result.duration_ms,
        )

    def _block_windows_update(self) -> DeploymentActionResult:
        """Stop and disable Windows Update service."""
        script = """
Stop-Service wuauserv -Force -ErrorAction SilentlyContinue
Set-Service wuauserv -StartupType Disabled -ErrorAction SilentlyContinue

Write-Output "Windows Update service disabled"
"""
        result = self._powershell.run_command(script.strip(), timeout_s=_DEFAULT_TIMEOUT_S)

        if result.exit_code == 0:
            return DeploymentActionResult(
                action_id="block_windows_update",
                status=DeploymentStatus.COMPLETED,
                message="Windows Update service disabled",
                technical_details=result.stdout,
                duration_ms=result.duration_ms,
            )
        return DeploymentActionResult(
            action_id="block_windows_update",
            status=DeploymentStatus.FAILED,
            message="Failed to disable Windows Update",
            technical_details=result.stderr,
            duration_ms=result.duration_ms,
        )

    def _setup_coding_environment(
        self, environment_name: str = "Dev"
    ) -> DeploymentActionResult:
        """Setup a clean coding environment with custom directory structure."""
        script = f"""
Write-Host "Initializing Developer Workspace..." -ForegroundColor Cyan

# Define the root workspace with custom name
$devRoot = "C:\\{environment_name}"

# Define the core directory structure
$directories = @(
    "$devRoot",
    "$devRoot\\Projects",
    "$devRoot\\Trading",
    "$devRoot\\LocalAI",
    "$devRoot\\GUI_Workspace",
    "$devRoot\\Scripts"
)

# Create the directories
$created = 0
$skipped = 0
foreach ($dir in $directories) {{
    if (-not (Test-Path $dir)) {{
        New-Item -ItemType Directory -Path $dir -Force | Out-Null
        Write-Host "Created: $dir" -ForegroundColor Green
        $created++
    }} else {{
        Write-Host "Exists: $dir" -ForegroundColor DarkGray
        $skipped++
    }}
}}

Write-Host "Setting Environment Variables..." -ForegroundColor Yellow

# 1. Create a DEV_ROOT variable for rapid terminal navigation
[Environment]::SetEnvironmentVariable("DEV_ROOT", $devRoot, "User")
Write-Host "Set DEV_ROOT to $devRoot" -ForegroundColor Green

# 2. Python Best Practice: Force pip to only install inside virtual environments
[Environment]::SetEnvironmentVariable("PIP_REQUIRE_VIRTUALENV", "true", "User")
Write-Host "Set PIP_REQUIRE_VIRTUALENV to true" -ForegroundColor Green

# 3. Add the custom Scripts folder to the User PATH
$userPath = [Environment]::GetEnvironmentVariable("PATH", "User")
$scriptsPath = "$devRoot\\Scripts"

if ($userPath -notmatch [regex]::Escape($scriptsPath)) {{
    if ($userPath -and $userPath.Substring($userPath.Length - 1) -ne ";") {{
        $userPath += ";"
    }}
    $newPath = $userPath + $scriptsPath
    [Environment]::SetEnvironmentVariable("PATH", $newPath, "User")
    Write-Host "Added $scriptsPath to User PATH." -ForegroundColor Green
}} else {{
    Write-Host "$scriptsPath is already in PATH." -ForegroundColor DarkGray
}}

Write-Host "Workspace configuration complete. Close and reopen PowerShell." -ForegroundColor Cyan
Write-Output "Created $created directories, $skipped already existed"
"""
        result = self._powershell.run_command(script.strip(), timeout_s=_DEFAULT_TIMEOUT_S)

        if result.exit_code == 0:
            return DeploymentActionResult(
                action_id="setup_coding_environment",
                status=DeploymentStatus.COMPLETED,
                message=(
                    f"Coding environment '{environment_name}' created at "
                    f"C:\\{environment_name}"
                ),
                technical_details=result.stdout,
                duration_ms=result.duration_ms,
            )
        return DeploymentActionResult(
            action_id="setup_coding_environment",
            status=DeploymentStatus.FAILED,
            message="Failed to setup coding environment",
            technical_details=result.stderr,
            duration_ms=result.duration_ms,
        )
