"""Unit tests for the typed application error hierarchy."""

from __future__ import annotations

import uuid

import pytest

from windows_control_center.core.errors.base import (
    AppError,
    CommandExecutionError,
    ConfigurationError,
    ElevationRequiredError,
    FeatureUnavailableError,
    NetworkOperationError,
    OperationCancelledError,
    OperationTimeoutError,
    PermissionDeniedError,
    PersistenceError,
    PowerShellExecutionError,
    ProcessOperationError,
    RegistryOperationError,
    ServiceOperationError,
    UnsupportedPlatformError,
    UpdateOperationError,
    ValidationError,
    WindowsApiError,
    WingetOperationError,
)

# All concrete error types that must exist and subclass AppError
_ALL_CONCRETE_ERRORS = [
    UnsupportedPlatformError,
    PermissionDeniedError,
    ElevationRequiredError,
    ValidationError,
    OperationCancelledError,
    OperationTimeoutError,
    WindowsApiError,
    PowerShellExecutionError,
    CommandExecutionError,
    RegistryOperationError,
    ServiceOperationError,
    ProcessOperationError,
    WingetOperationError,
    UpdateOperationError,
    ConfigurationError,
    PersistenceError,
    NetworkOperationError,
    FeatureUnavailableError,
]


@pytest.mark.unit
class TestAppErrorBase:
    def test_instantiates_with_required_fields(self) -> None:
        err = AppError(title="T", explanation="E")
        assert err.title == "T"
        assert err.explanation == "E"

    def test_auto_generates_correlation_id(self) -> None:
        err = AppError(title="T", explanation="E")
        assert err.correlation_id
        # Must be a valid UUID
        uuid.UUID(err.correlation_id)

    def test_accepts_explicit_correlation_id(self) -> None:
        cid = str(uuid.uuid4())
        err = AppError(title="T", explanation="E", correlation_id=cid)
        assert err.correlation_id == cid

    def test_two_instances_have_different_correlation_ids(self) -> None:
        e1 = AppError(title="T", explanation="E")
        e2 = AppError(title="T", explanation="E")
        assert e1.correlation_id != e2.correlation_id

    def test_str_contains_title_and_correlation_id(self) -> None:
        err = AppError(title="MyTitle", explanation="Some explanation")
        s = str(err)
        assert "MyTitle" in s
        assert err.correlation_id in s

    def test_optional_fields_default_to_empty_string(self) -> None:
        err = AppError(title="T", explanation="E")
        assert err.suggested_action == ""
        assert err.technical_details == ""

    def test_is_exception(self) -> None:
        err = AppError(title="T", explanation="E")
        assert isinstance(err, Exception)

    def test_can_be_raised_and_caught(self) -> None:
        with pytest.raises(AppError) as exc_info:
            raise AppError(title="Boom", explanation="Something broke")
        assert exc_info.value.title == "Boom"


@pytest.mark.unit
class TestUnsupportedPlatformError:
    def test_instantiates_with_platform_name(self) -> None:
        err = UnsupportedPlatformError(platform_name="Linux x86_64")
        assert err.platform_name == "Linux x86_64"
        assert err.title == "Unsupported Platform"
        assert "Linux x86_64" in err.explanation

    def test_is_app_error(self) -> None:
        err = UnsupportedPlatformError(platform_name="macOS")
        assert isinstance(err, AppError)


@pytest.mark.unit
class TestAllConcreteErrors:
    @pytest.mark.parametrize("error_class", _ALL_CONCRETE_ERRORS)
    def test_is_subclass_of_app_error(self, error_class: type) -> None:
        assert issubclass(error_class, AppError)

    @pytest.mark.parametrize(
        "error_class",
        [e for e in _ALL_CONCRETE_ERRORS if e is not UnsupportedPlatformError],
    )
    def test_instantiates_with_title_and_explanation(self, error_class: type) -> None:
        err = error_class(  # type: ignore[call-arg]
            title="Test Title",
            explanation="Test explanation.",
        )
        assert isinstance(err, AppError)
        assert err.title == "Test Title"
        assert err.explanation == "Test explanation."
        assert err.correlation_id

    @pytest.mark.parametrize(
        "error_class",
        [e for e in _ALL_CONCRETE_ERRORS if e is not UnsupportedPlatformError],
    )
    def test_can_be_raised_and_caught_as_app_error(self, error_class: type) -> None:
        with pytest.raises(AppError):
            raise error_class(title="X", explanation="Y")  # type: ignore[call-arg]
