"""Tests for benchmarking.parallel_engine."""

import asyncio
import pytest

from benchmarking.parallel_engine import (
    simulate_parallel_request,
    run_parallel_simulation,
    ParallelRequestResult,
)


class TestSimulateParallelRequest:
    def test_returns_result_type(self):
        result = asyncio.run(simulate_parallel_request(num_sub_services=3))
        assert isinstance(result, ParallelRequestResult)

    def test_sub_latencies_count(self):
        result = asyncio.run(simulate_parallel_request(num_sub_services=5))
        assert len(result.sub_latencies) == 5

    def test_total_equals_max(self):
        result = asyncio.run(simulate_parallel_request(num_sub_services=8))
        assert result.total_latency == pytest.approx(max(result.sub_latencies))

    def test_slowest_index_correct(self):
        result = asyncio.run(simulate_parallel_request(num_sub_services=8))
        assert result.sub_latencies[result.slowest_index] == result.total_latency

    def test_total_geq_any_sub(self):
        result = asyncio.run(simulate_parallel_request(num_sub_services=10))
        assert all(result.total_latency >= lat for lat in result.sub_latencies)

    def test_single_sub_service(self):
        result = asyncio.run(simulate_parallel_request(num_sub_services=1))
        assert result.total_latency == result.sub_latencies[0]
        assert result.slowest_index == 0


class TestRunParallelSimulation:
    def test_returns_correct_count(self):
        results = asyncio.run(
            run_parallel_simulation(
                num_parent_requests=10, num_sub_services=3, concurrency=5
            )
        )
        assert len(results) == 10

    def test_tail_amplification(self):
        """Fan-out p99 should be >= single-service p99 due to tail amplification."""
        import numpy as np
        from benchmarking.simulator import run_simulation

        rng_seed = 0
        import random
        random.seed(rng_seed)

        single_latencies = asyncio.run(
            run_simulation(
                num_requests=500,
                concurrency=50,
                tail_probability=0.05,  # exaggerated for reliable test
            )
        )
        single_p99 = float(np.percentile(single_latencies, 99))

        random.seed(rng_seed)
        parallel_results = asyncio.run(
            run_parallel_simulation(
                num_parent_requests=200,
                num_sub_services=10,
                concurrency=20,
                tail_probability=0.05,
            )
        )
        fan_out_p99 = float(np.percentile([r.total_latency for r in parallel_results], 99))

        assert fan_out_p99 >= single_p99
