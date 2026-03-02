"""Tests for benchmarking.simulator."""

import asyncio
import pytest

from benchmarking.simulator import simulate_service, run_simulation


class TestSimulateService:
    def test_returns_float(self):
        latency = asyncio.run(simulate_service())
        assert isinstance(latency, float)

    def test_fast_path_in_range(self):
        """All requests on the fast path should stay within the configured range."""
        latency = asyncio.run(
            simulate_service(tail_probability=0.0, fast_min_ms=10.0, fast_max_ms=30.0)
        )
        assert 10.0 <= latency <= 30.0

    def test_tail_path_in_range(self):
        """All requests forced to the tail path should stay within the tail range."""
        latency = asyncio.run(
            simulate_service(tail_probability=1.0, tail_min_ms=500.0, tail_max_ms=2000.0)
        )
        assert 500.0 <= latency <= 2000.0

    def test_positive_latency(self):
        latency = asyncio.run(simulate_service())
        assert latency > 0


class TestRunSimulation:
    def test_returns_correct_count(self):
        latencies = asyncio.run(run_simulation(num_requests=20, concurrency=5))
        assert len(latencies) == 20

    def test_all_positive(self):
        latencies = asyncio.run(run_simulation(num_requests=20, concurrency=5))
        assert all(lat > 0 for lat in latencies)

    def test_fast_only_range(self):
        latencies = asyncio.run(
            run_simulation(
                num_requests=50,
                concurrency=10,
                tail_probability=0.0,
                fast_min_ms=10.0,
                fast_max_ms=30.0,
            )
        )
        assert all(10.0 <= lat <= 30.0 for lat in latencies)
