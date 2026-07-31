"""Home page view — system dashboard with real-time metrics."""

from __future__ import annotations

import time
from typing import Any

import structlog
from PySide6.QtCore import QTimer
from PySide6.QtWidgets import (
    QGridLayout,
    QHBoxLayout,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)

from windows_control_center import __app_name__, __version__
from windows_control_center.core.platform.system_info import (
    SystemSnapshot,
    color_for_percent,
    format_bytes,
    get_snapshot,
)
from windows_control_center.ui.design.tokens import Spacing
from windows_control_center.ui.widgets.animated_status_tile import AnimatedStatusTile
from windows_control_center.ui.widgets.key_value_panel import KeyValuePanel
from windows_control_center.ui.widgets.last_updated_indicator import LastUpdatedIndicator
from windows_control_center.ui.widgets.loading_state import LoadingState
from windows_control_center.ui.widgets.metric_card import MetricCard
from windows_control_center.ui.widgets.page_header import PageHeader
from windows_control_center.ui.widgets.section_header import SectionHeader

_log: Any = structlog.get_logger(__name__)


class HomeView(QWidget):
    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setAccessibleName("Home")
        self._snapshot: SystemSnapshot | None = None
        self._build_ui()
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._refresh_data)
        self._timer.start(5000)
        self._refresh_data()

    def _build_ui(self) -> None:
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QScrollArea.Shape.NoFrame)
        scroll.setAccessibleName("Dashboard scroll area")
        outer.addWidget(scroll)

        container = QWidget()
        scroll.setWidget(container)

        layout = QVBoxLayout(container)
        layout.setContentsMargins(Spacing.XXL, Spacing.XL, Spacing.XXL, Spacing.XL)
        layout.setSpacing(Spacing.LG)

        self._header = PageHeader(
            title=__app_name__,
            subtitle=f"Version {__version__}",
            show_refresh=True,
        )
        self._header.refresh_requested.connect(self._refresh_data)
        layout.addWidget(self._header)

        self._last_updated = LastUpdatedIndicator()
        layout.addWidget(self._last_updated)

        self._hero_tile = AnimatedStatusTile("System Health", "Stable")
        self._hero_tile.set_status_color((80, 180, 80))
        layout.addWidget(self._hero_tile)

        self._loading_state = LoadingState("Refreshing metrics…")
        self._loading_state.setVisible(False)
        layout.addWidget(self._loading_state)

        metrics_grid = QGridLayout()
        metrics_grid.setSpacing(Spacing.MD)
        metrics_grid.setColumnStretch(0, 1)
        metrics_grid.setColumnStretch(1, 1)
        metrics_grid.setColumnStretch(2, 1)
        metrics_grid.setColumnStretch(3, 1)

        self._cpu_card = MetricCard("CPU", status_color=(16, 124, 16))
        self._ram_card = MetricCard("Memory", status_color=(16, 124, 16))
        self._disk_card = MetricCard("Disk (C:)", status_color=(16, 124, 16))
        self._net_card = MetricCard("Network", status_color=(16, 124, 16))

        metrics_grid.addWidget(self._cpu_card, 0, 0)
        metrics_grid.addWidget(self._ram_card, 0, 1)
        metrics_grid.addWidget(self._disk_card, 0, 2)
        metrics_grid.addWidget(self._net_card, 0, 3)
        layout.addLayout(metrics_grid)

        details_row = QHBoxLayout()
        details_row.setSpacing(Spacing.LG)

        left_col = QVBoxLayout()
        left_col.setSpacing(Spacing.MD)

        left_col.addWidget(SectionHeader("System Details"))
        self._system_panel = KeyValuePanel()
        self._system_panel.add_row("CPU Cores")
        self._system_panel.add_row("Logical Processors")
        self._system_panel.add_row("CPU Frequency")
        self._system_panel.add_separator()
        self._system_panel.add_row("Total Memory")
        self._system_panel.add_row("Available Memory")
        self._system_panel.add_row("Memory Usage")
        left_col.addWidget(self._system_panel)
        left_col.addStretch()

        details_row.addLayout(left_col, stretch=1)

        right_col = QVBoxLayout()
        right_col.setSpacing(Spacing.MD)

        right_col.addWidget(SectionHeader("Network & Disk"))
        self._network_panel = KeyValuePanel()
        self._network_panel.add_row("Hostname")
        self._network_panel.add_row("Bytes Sent")
        self._network_panel.add_row("Bytes Received")
        self._network_panel.add_row("Active Connections")
        right_col.addWidget(self._network_panel)

        self._disk_panel = KeyValuePanel()
        self._disk_panel.add_row("Path")
        self._disk_panel.add_row("Total Space")
        self._disk_panel.add_row("Used Space")
        self._disk_panel.add_row("Free Space")
        self._disk_panel.add_row("Usage")
        right_col.addWidget(self._disk_panel)
        right_col.addStretch()

        details_row.addLayout(right_col, stretch=1)
        layout.addLayout(details_row)

        layout.addStretch()

    def _refresh_data(self) -> None:
        self._loading_state.setVisible(True)
        try:
            snap = get_snapshot()
            self._snapshot = snap
            self._update_cards(snap)
            self._update_panels(snap)
            self._last_updated.set_timestamp(time.strftime("%H:%M:%S"))
            self._last_updated.set_fresh(True)
            self._hero_tile.set_value("Stable")
            self._hero_tile.animate_in()
        except Exception as exc:
            _log.error("home_refresh_failed", error=str(exc))
            self._last_updated.set_fresh(False)
        finally:
            self._loading_state.setVisible(False)

    def _update_cards(self, snap: SystemSnapshot) -> None:
        cpu_pct = snap.cpu.percent
        self._cpu_card.set_value(f"{cpu_pct:.0f}%")
        self._hero_tile.set_status_color(color_for_percent(cpu_pct))
        self._cpu_card.set_subtitle(f"{snap.cpu.logical_count} logical cores")
        self._cpu_card.set_status_color(color_for_percent(cpu_pct))
        self._cpu_card.set_series([max(0.0, cpu_pct - 2), cpu_pct, min(100.0, cpu_pct + 3)], color=color_for_percent(cpu_pct))

        ram_pct = snap.memory.percent
        self._ram_card.set_value(f"{ram_pct:.0f}%")
        self._ram_card.set_subtitle(f"{snap.memory.used_gb} / {snap.memory.total_gb} GB")
        self._ram_card.set_status_color(color_for_percent(ram_pct))
        self._ram_card.set_series([max(0.0, ram_pct - 4), ram_pct, min(100.0, ram_pct + 5)], color=color_for_percent(ram_pct))

        if snap.disks:
            d = snap.disks[0]
            self._disk_card.set_value(f"{d.percent:.0f}%")
            self._disk_card.set_subtitle(f"{d.free_gb} GB free")
            self._disk_card.set_status_color(color_for_percent(d.percent))
            self._disk_card.set_series([max(0.0, d.percent - 2), d.percent, min(100.0, d.percent + 3)], color=color_for_percent(d.percent))

        self._net_card.set_value(f"{snap.network.connections}")
        self._net_card.set_subtitle("active connections")
        self._net_card.set_series([max(0.0, snap.network.connections - 2), snap.network.connections, snap.network.connections + 1], color=(76, 163, 228))

    def _update_panels(self, snap: SystemSnapshot) -> None:
        self._system_panel.set_value("CPU Cores", str(snap.cpu.core_count))
        self._system_panel.set_value("Logical Processors", str(snap.cpu.logical_count))
        freq = f"{snap.cpu.frequency_mhz:.0f} MHz" if snap.cpu.frequency_mhz else "\u2014"
        self._system_panel.set_value("CPU Frequency", freq)
        self._system_panel.set_value("Total Memory", f"{snap.memory.total_gb} GB")
        self._system_panel.set_value("Available Memory", f"{snap.memory.available_gb} GB")
        self._system_panel.set_value("Memory Usage", f"{snap.memory.percent:.1f}%")

        self._network_panel.set_value("Hostname", snap.network.hostname)
        self._network_panel.set_value("Bytes Sent", format_bytes(snap.network.bytes_sent))
        self._network_panel.set_value(
            "Bytes Received", format_bytes(snap.network.bytes_recv)
        )
        self._network_panel.set_value(
            "Active Connections", str(snap.network.connections)
        )

        if snap.disks:
            d = snap.disks[0]
            self._disk_panel.set_value("Path", d.path)
            self._disk_panel.set_value("Total Space", f"{d.total_gb} GB")
            self._disk_panel.set_value("Used Space", f"{d.used_gb} GB")
            self._disk_panel.set_value("Free Space", f"{d.free_gb} GB")
            self._disk_panel.set_value("Usage", f"{d.percent:.1f}%")

    def cleanup(self) -> None:
        self._timer.stop()
