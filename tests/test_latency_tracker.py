"""Tests for benchmarking.latency_tracker."""

import pytest
import numpy as np

from benchmarking.latency_tracker import LatencyTracker


class TestLatencyTrackerBasics:
    def test_record_and_count(self):
        tracker = LatencyTracker()
        assert tracker.count == 0
        tracker.record(10.0)
        assert tracker.count == 1
        tracker.record(20.0)
        assert tracker.count == 2

    def test_record_many(self):
        tracker = LatencyTracker()
        tracker.record_many([1.0, 2.0, 3.0])
        assert tracker.count == 3

    def test_samples_returns_copy(self):
        tracker = LatencyTracker()
        tracker.record_many([5.0, 15.0])
        copy = tracker.samples()
        copy.append(999.0)
        assert tracker.count == 2  # original unaffected

    def test_percentile_raises_on_empty(self):
        tracker = LatencyTracker()
        with pytest.raises(ValueError):
            tracker.percentile(50)

    def test_summary_raises_on_empty(self):
        tracker = LatencyTracker()
        with pytest.raises(ValueError):
            tracker.summary()


class TestLatencyTrackerPercentiles:
    def setup_method(self):
        rng = np.random.default_rng(seed=42)
        self.samples = rng.uniform(10, 30, 10_000).tolist()
        self.tracker = LatencyTracker()
        self.tracker.record_many(self.samples)

    def test_percentile_ordering(self):
        p50 = self.tracker.percentile(50)
        p95 = self.tracker.percentile(95)
        p99 = self.tracker.percentile(99)
        assert p50 <= p95 <= p99

    def test_summary_keys(self):
        stats = self.tracker.summary()
        expected_keys = {"count", "min", "mean", "p50", "p75", "p95", "p99", "p99_9", "max"}
        assert expected_keys == set(stats.keys())

    def test_summary_count(self):
        stats = self.tracker.summary()
        assert stats["count"] == 10_000

    def test_summary_min_max_bounds(self):
        stats = self.tracker.summary()
        assert stats["min"] >= 10.0
        assert stats["max"] <= 30.0

    def test_summary_mean_in_range(self):
        stats = self.tracker.summary()
        assert 10.0 <= stats["mean"] <= 30.0

    def test_p99_within_range(self):
        stats = self.tracker.summary()
        assert stats["p99"] >= stats["p95"]

    def test_single_sample(self):
        tracker = LatencyTracker()
        tracker.record(42.0)
        stats = tracker.summary()
        assert stats["p50"] == pytest.approx(42.0)
        assert stats["p99"] == pytest.approx(42.0)
