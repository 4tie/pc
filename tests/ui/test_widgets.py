"""UI tests for reusable widget components."""

from __future__ import annotations

import pytest

try:
    from PySide6.QtWidgets import QApplication

    _QT_AVAILABLE = True
except ImportError:
    _QT_AVAILABLE = False

pytestmark = pytest.mark.skipif(
    not _QT_AVAILABLE, reason="Qt not available"
)


@pytest.fixture(scope="session")
def qapp() -> QApplication:
    app = QApplication.instance()
    if app is None:
        app = QApplication([])
    return app  # type: ignore[return-value]


@pytest.mark.ui
class TestPageHeader:
    def test_creation(self, qapp: QApplication) -> None:
        from windows_control_center.ui.widgets.page_header import PageHeader

        w = PageHeader(title="Test Page")
        assert w is not None
        assert w.accessibleName() == "Test Page page header"

    def test_with_refresh(self, qapp: QApplication) -> None:
        from windows_control_center.ui.widgets.page_header import PageHeader

        w = PageHeader(title="Test", show_refresh=True)
        assert w is not None

    def test_set_last_updated(self, qapp: QApplication) -> None:
        from windows_control_center.ui.widgets.page_header import PageHeader

        w = PageHeader(title="Test")
        w.set_last_updated("12:00:00")
        assert w is not None


@pytest.mark.ui
class TestSectionHeader:
    def test_creation(self, qapp: QApplication) -> None:
        from windows_control_center.ui.widgets.section_header import SectionHeader

        w = SectionHeader(title="Section")
        assert w is not None
        assert w.accessibleName() == "Section section header"


@pytest.mark.ui
class TestMetricCard:
    def test_creation(self, qapp: QApplication) -> None:
        from windows_control_center.ui.widgets.metric_card import MetricCard

        card = MetricCard(title="CPU", value="50%", subtitle="4 cores")
        assert card is not None

    def test_set_value(self, qapp: QApplication) -> None:
        from windows_control_center.ui.widgets.metric_card import MetricCard

        card = MetricCard(title="CPU")
        card.set_value("75%")
        assert card is not None

    def test_set_subtitle(self, qapp: QApplication) -> None:
        from windows_control_center.ui.widgets.metric_card import MetricCard

        card = MetricCard(title="CPU")
        card.set_subtitle("test")
        assert card is not None

    def test_set_status_color(self, qapp: QApplication) -> None:
        from windows_control_center.ui.widgets.metric_card import MetricCard

        card = MetricCard(title="CPU", status_color=(16, 124, 16))
        card.set_status_color((220, 38, 38))
        assert card is not None

    def test_clear_status_color(self, qapp: QApplication) -> None:
        from windows_control_center.ui.widgets.metric_card import MetricCard

        card = MetricCard(title="CPU", status_color=(16, 124, 16))
        card.set_status_color(None)
        assert card is not None


@pytest.mark.ui
class TestRiskBadge:
    def test_creation(self, qapp: QApplication) -> None:
        from windows_control_center.ui.widgets.risk_badge import RiskBadge

        badge = RiskBadge(level="low")
        assert badge is not None
        assert "Low" in badge.text()

    def test_set_level(self, qapp: QApplication) -> None:
        from windows_control_center.ui.widgets.risk_badge import RiskBadge

        badge = RiskBadge(level="low")
        badge.set_level("critical")
        assert "Critical" in badge.text()


@pytest.mark.ui
class TestHealthBadge:
    def test_healthy(self, qapp: QApplication) -> None:
        from windows_control_center.ui.widgets.health_badge import HealthBadge

        badge = HealthBadge(healthy=True)
        assert "Healthy" in badge.text()

    def test_degraded(self, qapp: QApplication) -> None:
        from windows_control_center.ui.widgets.health_badge import HealthBadge

        badge = HealthBadge(healthy=False)
        assert "Degraded" in badge.text()

    def test_custom_text(self, qapp: QApplication) -> None:
        from windows_control_center.ui.widgets.health_badge import HealthBadge

        badge = HealthBadge(healthy=True, text="Custom")
        assert "Custom" in badge.text()


@pytest.mark.ui
class TestEmptyState:
    def test_creation(self, qapp: QApplication) -> None:
        from windows_control_center.ui.widgets.empty_state import EmptyState

        w = EmptyState(title="No items", description="Nothing here")
        assert w is not None


@pytest.mark.ui
class TestLoadingState:
    def test_creation(self, qapp: QApplication) -> None:
        from windows_control_center.ui.widgets.loading_state import LoadingState

        w = LoadingState(message="Loading...")
        assert w is not None

    def test_set_message(self, qapp: QApplication) -> None:
        from windows_control_center.ui.widgets.loading_state import LoadingState

        w = LoadingState()
        w.set_message("Please wait")
        assert w is not None


@pytest.mark.ui
class TestErrorState:
    def test_creation(self, qapp: QApplication) -> None:
        from windows_control_center.ui.widgets.error_state import ErrorState

        w = ErrorState(title="Error", explanation="Something broke")
        assert w is not None

    def test_set_error(self, qapp: QApplication) -> None:
        from windows_control_center.ui.widgets.error_state import ErrorState

        w = ErrorState()
        w.set_error("Oops", "Details here", "Traceback...")
        assert w is not None


@pytest.mark.ui
class TestProgressDisplay:
    def test_creation(self, qapp: QApplication) -> None:
        from windows_control_center.ui.widgets.progress_display import ProgressDisplay

        w = ProgressDisplay(label="Progress")
        assert w is not None

    def test_set_progress(self, qapp: QApplication) -> None:
        from windows_control_center.ui.widgets.progress_display import ProgressDisplay

        w = ProgressDisplay()
        w.set_progress(50)
        assert w is not None

    def test_set_label(self, qapp: QApplication) -> None:
        from windows_control_center.ui.widgets.progress_display import ProgressDisplay

        w = ProgressDisplay()
        w.set_label("Done")
        assert w is not None


@pytest.mark.ui
class TestCopyableValue:
    def test_creation(self, qapp: QApplication) -> None:
        from windows_control_center.ui.widgets.copyable_value import CopyableValue

        w = CopyableValue(label="IP", value="192.168.1.1")
        assert w is not None

    def test_set_value(self, qapp: QApplication) -> None:
        from windows_control_center.ui.widgets.copyable_value import CopyableValue

        w = CopyableValue()
        w.set_value("new value")
        assert w is not None


@pytest.mark.ui
class TestKeyValuePanel:
    def test_creation(self, qapp: QApplication) -> None:
        from windows_control_center.ui.widgets.key_value_panel import KeyValuePanel

        panel = KeyValuePanel()
        assert panel is not None

    def test_add_row(self, qapp: QApplication) -> None:
        from windows_control_center.ui.widgets.key_value_panel import KeyValuePanel

        panel = KeyValuePanel()
        panel.add_row("Key", "Value")
        assert panel.get_value("Key") == "Value"

    def test_set_value(self, qapp: QApplication) -> None:
        from windows_control_center.ui.widgets.key_value_panel import KeyValuePanel

        panel = KeyValuePanel()
        panel.add_row("Key", "Old")
        panel.set_value("Key", "New")
        assert panel.get_value("Key") == "New"

    def test_get_missing_key(self, qapp: QApplication) -> None:
        from windows_control_center.ui.widgets.key_value_panel import KeyValuePanel

        panel = KeyValuePanel()
        assert panel.get_value("Missing") == ""

    def test_add_separator(self, qapp: QApplication) -> None:
        from windows_control_center.ui.widgets.key_value_panel import KeyValuePanel

        panel = KeyValuePanel()
        panel.add_row("A", "1")
        panel.add_separator()
        panel.add_row("B", "2")
        assert panel.get_value("A") == "1"


@pytest.mark.ui
class TestSettingsRow:
    def test_creation(self, qapp: QApplication) -> None:
        from windows_control_center.ui.widgets.settings_row import SettingsRow

        row = SettingsRow(label="Test Setting")
        assert row is not None

    def test_add_check(self, qapp: QApplication) -> None:
        from windows_control_center.ui.widgets.settings_row import SettingsRow

        row = SettingsRow(label="Toggle")
        cb = row.add_check(checked=True)
        assert cb.isChecked()

    def test_add_combo(self, qapp: QApplication) -> None:
        from windows_control_center.ui.widgets.settings_row import SettingsRow

        row = SettingsRow(label="Select")
        combo = row.add_combo(["A", "B", "C"], current=1)
        assert combo.currentIndex() == 1

    def test_add_label(self, qapp: QApplication) -> None:
        from windows_control_center.ui.widgets.settings_row import SettingsRow

        row = SettingsRow(label="Info")
        lbl = row.add_label("Hello")
        assert lbl.text() == "Hello"


@pytest.mark.ui
class TestLastUpdatedIndicator:
    def test_creation(self, qapp: QApplication) -> None:
        from windows_control_center.ui.widgets.last_updated_indicator import LastUpdatedIndicator

        w = LastUpdatedIndicator()
        assert w is not None

    def test_set_timestamp(self, qapp: QApplication) -> None:
        from windows_control_center.ui.widgets.last_updated_indicator import LastUpdatedIndicator

        w = LastUpdatedIndicator()
        w.set_timestamp("12:34:56")
        assert w is not None

    def test_set_fresh(self, qapp: QApplication) -> None:
        from windows_control_center.ui.widgets.last_updated_indicator import LastUpdatedIndicator

        w = LastUpdatedIndicator()
        w.set_fresh(True)
        w.set_fresh(False)
        assert w is not None


@pytest.mark.ui
class TestSearchField:
    def test_creation(self, qapp: QApplication) -> None:
        from windows_control_center.ui.widgets.filter_bar import SearchField

        w = SearchField(placeholder="Search...")
        assert w is not None

    def test_text(self, qapp: QApplication) -> None:
        from windows_control_center.ui.widgets.filter_bar import SearchField

        w = SearchField()
        w.set_text("hello")
        assert w.text() == "hello"

    def test_clear(self, qapp: QApplication) -> None:
        from windows_control_center.ui.widgets.filter_bar import SearchField

        w = SearchField()
        w.set_text("hello")
        w.clear()
        assert w.text() == ""

    def test_set_placeholder(self, qapp: QApplication) -> None:
        from windows_control_center.ui.widgets.filter_bar import SearchField

        w = SearchField()
        w.set_placeholder("New placeholder")
        assert w is not None
