from __future__ import annotations

from windows_control_center.ui.widgets.loading_state import LoadingState
from windows_control_center.ui.widgets.metric_card import MetricCard
from windows_control_center.ui.widgets.sparkline_chart import SparklineChart


def test_loading_state_updates_message(qapp) -> None:
    state = LoadingState("Loading")
    state.set_message("Refreshing")

    assert state._label.text() == "Refreshing"


def test_metric_card_uses_sparkline_chart(qapp) -> None:
    card = MetricCard("CPU")
    card.show()
    card.set_series([10, 14, 18], color=(16, 124, 16))
    qapp.processEvents()

    assert card._sparkline.isVisible()
    assert card._sparkline.series() == [10, 14, 18]


def test_sparkline_chart_exposes_series_and_color(qapp) -> None:
    chart = SparklineChart()
    chart.set_series([3, 6, 9])
    chart.set_color((10, 20, 30))

    assert chart.series() == [3, 6, 9]
    assert chart.color() == (10, 20, 30)
