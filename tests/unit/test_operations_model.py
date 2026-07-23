"""Unit tests for the operation framework domain models."""

from __future__ import annotations

import uuid
from datetime import datetime

import pytest

from windows_control_center.core.operations.model import (
    OperationRequest,
    OperationResult,
    OperationStatus,
    RiskLevel,
)


@pytest.mark.unit
class TestRiskLevel:
    def test_all_levels_exist(self) -> None:
        levels = {r.value for r in RiskLevel}
        assert "read_only" in levels
        assert "low" in levels
        assert "moderate" in levels
        assert "high" in levels
        assert "critical" in levels

    def test_read_only_does_not_require_confirmation(self) -> None:
        assert RiskLevel.READ_ONLY.requires_confirmation is False

    def test_low_does_not_require_confirmation(self) -> None:
        assert RiskLevel.LOW.requires_confirmation is False

    def test_moderate_requires_confirmation(self) -> None:
        assert RiskLevel.MODERATE.requires_confirmation is True

    def test_high_requires_confirmation(self) -> None:
        assert RiskLevel.HIGH.requires_confirmation is True

    def test_critical_requires_confirmation(self) -> None:
        assert RiskLevel.CRITICAL.requires_confirmation is True

    def test_read_only_does_not_require_elevation(self) -> None:
        assert RiskLevel.READ_ONLY.requires_elevation is False

    def test_high_requires_elevation(self) -> None:
        assert RiskLevel.HIGH.requires_elevation is True

    def test_critical_requires_elevation(self) -> None:
        assert RiskLevel.CRITICAL.requires_elevation is True

    def test_only_critical_is_blocked_in_normal_mode(self) -> None:
        blocked = [r for r in RiskLevel if r.is_blocked_in_normal_mode]
        assert blocked == [RiskLevel.CRITICAL]

    def test_display_label_is_non_empty_string(self) -> None:
        for level in RiskLevel:
            assert isinstance(level.display_label, str)
            assert len(level.display_label) > 0


@pytest.mark.unit
class TestOperationStatus:
    def test_all_statuses_exist(self) -> None:
        statuses = set(OperationStatus)
        assert OperationStatus.PENDING in statuses
        assert OperationStatus.SUCCEEDED in statuses
        assert OperationStatus.FAILED in statuses
        assert OperationStatus.CANCELLED in statuses
        assert OperationStatus.TIMED_OUT in statuses


@pytest.mark.unit
class TestOperationRequest:
    def _make(self, **kwargs: object) -> OperationRequest:
        defaults: dict[str, object] = {
            "operation_name": "test_op",
            "module_id": "test_module",
            "risk_level": RiskLevel.LOW,
            "description": "A test operation",
        }
        defaults.update(kwargs)
        return OperationRequest(**defaults)  # type: ignore[arg-type]

    def test_auto_generates_operation_id(self) -> None:
        req = self._make()
        uuid.UUID(req.operation_id)  # must be valid UUID

    def test_two_requests_have_different_ids(self) -> None:
        r1 = self._make()
        r2 = self._make()
        assert r1.operation_id != r2.operation_id

    def test_auto_generates_correlation_id(self) -> None:
        req = self._make()
        uuid.UUID(req.correlation_id)

    def test_created_at_is_datetime(self) -> None:
        req = self._make()
        assert isinstance(req.created_at, datetime)

    def test_parameters_default_to_empty_dict(self) -> None:
        req = self._make()
        assert req.parameters == {}

    def test_supports_cancellation_defaults_false(self) -> None:
        req = self._make()
        assert req.supports_cancellation is False


@pytest.mark.unit
class TestOperationResult:
    def _make(self, status: OperationStatus = OperationStatus.SUCCEEDED) -> OperationResult:
        return OperationResult(
            operation_id=str(uuid.uuid4()),
            operation_name="test_op",
            status=status,
        )

    def test_succeeded_true_only_on_succeeded(self) -> None:
        assert self._make(OperationStatus.SUCCEEDED).succeeded is True
        assert self._make(OperationStatus.FAILED).succeeded is False

    def test_failed_true_only_on_failed(self) -> None:
        assert self._make(OperationStatus.FAILED).failed is True
        assert self._make(OperationStatus.SUCCEEDED).failed is False

    def test_was_cancelled_true_only_on_cancelled(self) -> None:
        assert self._make(OperationStatus.CANCELLED).was_cancelled is True
        assert self._make(OperationStatus.SUCCEEDED).was_cancelled is False

    def test_rollback_not_available_by_default(self) -> None:
        assert self._make().rollback_available is False
