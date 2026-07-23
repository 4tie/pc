"""Unit tests for Driver service."""

from __future__ import annotations

from unittest.mock import MagicMock

import pytest

from windows_control_center.core.services.driver_service import DriverService
from windows_control_center.domain.models.system import CommandResult


@pytest.mark.unit
class TestDriverService:
    def _make_result(self, stdout: str = "", exit_code: int = 0) -> CommandResult:
        return CommandResult(exit_code=exit_code, stdout=stdout, stderr="", duration_ms=100)

    def _make_svc(self, result: CommandResult) -> DriverService:
        executor = MagicMock()
        executor.run.return_value = result
        return DriverService(executor=executor)

    def test_list_drivers(self) -> None:
        svc = self._make_svc(self._make_result(
            stdout='[{"ProviderName":"Intel","Date":"2024-01-01","Version":"1.0","ClassName":"Display","InfName":"oem0.inf","DeviceID":"PCI\\\\VEN_8086"}]'
        ))
        result = svc.list_drivers()
        assert len(result) == 1
        assert result[0].provider == "Intel"

    def test_list_drivers_empty(self) -> None:
        svc = self._make_svc(self._make_result(stdout="[]"))
        result = svc.list_drivers()
        assert len(result) == 0

    def test_list_drivers_invalid_json(self) -> None:
        svc = self._make_svc(self._make_result(stdout="not json"))
        result = svc.list_drivers()
        assert len(result) == 0

    def test_list_drivers_single_dict(self) -> None:
        svc = self._make_svc(self._make_result(
            stdout='{"ProviderName":"NVIDIA","Date":"2024-06-01","Version":"2.0","ClassName":"Display","InfName":"oem1.inf","DeviceID":"PCI\\\\VEN_10DE"}'
        ))
        result = svc.list_drivers()
        assert len(result) == 1
        assert result[0].provider == "NVIDIA"

    def test_export_drivers_success(self) -> None:
        svc = self._make_svc(self._make_result(exit_code=0))
        result = svc.export_drivers("C:\\\\Drivers")
        assert result.succeeded

    def test_export_drivers_failure(self) -> None:
        svc = self._make_svc(self._make_result(exit_code=1))
        result = svc.export_drivers("C:\\\\Drivers")
        assert result.failed
