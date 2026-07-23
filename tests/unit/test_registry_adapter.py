"""Unit tests for registry adapter."""

from __future__ import annotations

from unittest.mock import MagicMock, patch

import pytest

from windows_control_center.core.platform.registry import (
    RegistryAdapter,
    _get_hive,
    _parse_type,
    _type_name,
)
from windows_control_center.core.errors.base import RegistryOperationError
from windows_control_center.core.operations.model import OperationStatus


@pytest.mark.unit
class TestRegistryAdapter:
    def test_get_hive_invalid(self) -> None:
        with pytest.raises(RegistryOperationError, match="not recognized"):
            _get_hive("INVALID")

    def test_type_name_unknown(self) -> None:
        result = _type_name(999)
        assert "999" in result

    def test_parse_type_unknown(self) -> None:
        result = _parse_type("UNKNOWN_TYPE")
        assert isinstance(result, int)

    def test_read_value_not_available(self) -> None:
        adapter = RegistryAdapter()
        with patch.dict("sys.modules", {"winreg": None}):
            with pytest.raises(RegistryOperationError, match="not available"):
                adapter.read_value("HKCU", "path", "name")

    def test_write_value_not_available(self) -> None:
        adapter = RegistryAdapter()
        with patch.dict("sys.modules", {"winreg": None}):
            result = adapter.write_value(
                "HKCU", "path", "name", "REG_SZ", "data"
            )
            assert result.status == OperationStatus.FAILED

    def test_backup_value_no_existing(self) -> None:
        adapter = RegistryAdapter()
        with patch.object(adapter, "read_value", side_effect=RegistryOperationError(
            title="test", explanation="test"
        )):
            adapter._backup_value("HKCU", "path", "name")
