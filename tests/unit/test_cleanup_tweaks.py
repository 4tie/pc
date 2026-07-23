"""Unit tests for Cleanup and Tweaks modules."""

from __future__ import annotations

import os
import tempfile

import pytest

from windows_control_center.core.services.cleanup_service import CleanupService
from windows_control_center.core.services.tweak_service import TweakService
from windows_control_center.domain.models.system import CleanupTarget, SystemTweak
from windows_control_center.modules.cleanup.viewmodel import CleanupViewModel
from windows_control_center.modules.tweaks.viewmodel import TweakViewModel


@pytest.mark.unit
class TestCleanupService:
    def test_scan_returns_list(self) -> None:
        svc = CleanupService()
        targets = svc.scan_targets()
        assert isinstance(targets, list)

    def test_scan_returns_cleanup_targets(self) -> None:
        svc = CleanupService()
        targets = svc.scan_targets()
        for t in targets:
            assert isinstance(t, CleanupTarget)
            assert t.name
            assert t.path
            assert t.category in (
                "temp", "prefetch", "recycle_bin", "Temp", "Prefetch", "Recycle Bin"
            )

    def test_clean_target_not_found(self) -> None:
        svc = CleanupService()
        target = CleanupTarget(
            name="fake", path="Z:\\nonexistent", size_bytes=0,
            category="temp", selected=True,
        )
        result = svc.clean_target(target)
        assert result.failed

    def test_clean_target_success(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            fpath = os.path.join(tmpdir, "test.txt")
            with open(fpath, "w") as f:
                f.write("data")
            svc = CleanupService()
            target = CleanupTarget(
                name="Test file", path=fpath, size_bytes=4,
                category="temp", selected=True,
            )
            result = svc.clean_target(target)
            assert result.succeeded
            assert not os.path.exists(fpath)

    def test_clean_all_empty(self) -> None:
        svc = CleanupService()
        result = svc.clean_all([])
        assert result.succeeded

    def test_clean_all_success(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            fpath = os.path.join(tmpdir, "cleanup_test.txt")
            with open(fpath, "w") as f:
                f.write("data")
            svc = CleanupService()
            targets = [CleanupTarget(
                name="Test", path=fpath, size_bytes=4,
                category="temp", selected=True,
            )]
            result = svc.clean_all(targets)
            assert result.succeeded
            assert not os.path.exists(fpath)


@pytest.mark.unit
class TestTweakService:
    def test_list_tweaks(self) -> None:
        svc = TweakService()
        tweaks = svc.list_tweaks()
        assert isinstance(tweaks, list)
        assert len(tweaks) >= 1
        for t in tweaks:
            assert isinstance(t, SystemTweak)
            assert t.id
            assert t.name
            assert t.category in ("power", "visual", "privacy", "Power", "Visual", "Privacy")

    def test_apply_tweak_invalid(self) -> None:
        svc = TweakService()
        tweak = SystemTweak(
            id="nonexistent", name="Fake", category="power",
            description="desc", current_value="current",
            recommended_value="rec", risk_level="low",
        )
        result = svc.apply_tweak(tweak)
        assert result.failed

    def test_apply_tweak_success(self) -> None:
        svc = TweakService()
        tweaks = svc.list_tweaks()
        # Find one that is not "currently active"
        for t in tweaks:
            if t.current_value != t.recommended_value:
                result = svc.apply_tweak(t)
                assert result.succeeded
                return
        pytest.skip("No applicable tweak found")


@pytest.mark.unit
class TestCleanupViewModel:
    def test_scan_targets(self) -> None:
        vm = CleanupViewModel()
        targets = vm.scan_targets()
        assert isinstance(targets, list)

    def test_toggle_target(self) -> None:
        vm = CleanupViewModel()
        targets = vm.scan_targets()
        if targets:
            vm.toggle_target(0, True)
            assert vm._targets[0].selected is True
            vm.toggle_target(0, False)
            assert vm._targets[0].selected is False

    def test_toggle_target_out_of_range(self) -> None:
        vm = CleanupViewModel()
        vm.scan_targets()
        vm.toggle_target(999, True)  # Should not raise


@pytest.mark.unit
class TestTweakViewModel:
    def test_load_tweaks(self) -> None:
        vm = TweakViewModel()
        tweaks = vm.load_tweaks()
        assert isinstance(tweaks, list)

    def test_filter(self) -> None:
        vm = TweakViewModel()
        vm.load_tweaks()
        filtered = vm.set_filter("power")
        assert all("power" in t.name.lower() or "power" in t.category.lower() for t in filtered)

    def test_filter_empty(self) -> None:
        vm = TweakViewModel()
        vm.load_tweaks()
        filtered = vm.set_filter("zzz_nonexistent_zzz")
        assert len(filtered) == 0
