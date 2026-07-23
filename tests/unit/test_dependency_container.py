"""Unit tests for the dependency injection container."""

from __future__ import annotations

import pytest

from windows_control_center.app.dependency_container import DependencyContainer

# ---------------------------------------------------------------------------
# Minimal interface/implementation pairs for testing
# ---------------------------------------------------------------------------

class IServiceA:
    pass


class IServiceB:
    pass


class ConcreteA(IServiceA):
    pass


class ConcreteB(IServiceB):
    def __init__(self, value: int) -> None:
        self.value = value


@pytest.mark.unit
class TestDependencyContainer:
    def test_register_and_resolve(self) -> None:
        container = DependencyContainer()
        instance = ConcreteA()
        container.register(IServiceA, instance)
        resolved = container.resolve(IServiceA)
        assert resolved is instance

    def test_resolve_returns_exact_instance(self) -> None:
        container = DependencyContainer()
        a1 = ConcreteA()
        container.register(IServiceA, a1)
        assert container.resolve(IServiceA) is a1

    def test_raises_on_duplicate_registration(self) -> None:
        container = DependencyContainer()
        container.register(IServiceA, ConcreteA())
        with pytest.raises(KeyError, match="IServiceA"):
            container.register(IServiceA, ConcreteA())

    def test_raises_on_unregistered_resolve(self) -> None:
        container = DependencyContainer()
        with pytest.raises(KeyError, match="IServiceA"):
            container.resolve(IServiceA)

    def test_is_registered_true_for_known(self) -> None:
        container = DependencyContainer()
        container.register(IServiceA, ConcreteA())
        assert container.is_registered(IServiceA) is True

    def test_is_registered_false_for_unknown(self) -> None:
        container = DependencyContainer()
        assert container.is_registered(IServiceA) is False

    def test_multiple_services_coexist(self) -> None:
        container = DependencyContainer()
        a = ConcreteA()
        b = ConcreteB(value=42)
        container.register(IServiceA, a)
        container.register(IServiceB, b)
        assert container.resolve(IServiceA) is a
        assert container.resolve(IServiceB) is b

    def test_registration_count(self) -> None:
        container = DependencyContainer()
        assert container.registration_count() == 0
        container.register(IServiceA, ConcreteA())
        assert container.registration_count() == 1
        container.register(IServiceB, ConcreteB(value=1))
        assert container.registration_count() == 2

    def test_registered_types_lists_interfaces(self) -> None:
        container = DependencyContainer()
        container.register(IServiceA, ConcreteA())
        container.register(IServiceB, ConcreteB(value=1))
        types = container.registered_types()
        assert IServiceA in types
        assert IServiceB in types

    def test_empty_container_has_no_registered_types(self) -> None:
        container = DependencyContainer()
        assert container.registered_types() == []
