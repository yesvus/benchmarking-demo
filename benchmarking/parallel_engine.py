"""Parallel execution engine.

Models a *fan-out* scenario: a single "Parent Request" triggers N sub-service
calls in parallel.  Because all sub-results must arrive before the parent can
respond, the total observed latency equals the *slowest* sub-service – the
"short stave in the barrel" (also known as the tail-amplification effect).
"""

from __future__ import annotations

import asyncio
from dataclasses import dataclass, field

from benchmarking.simulator import simulate_service


@dataclass
class ParallelRequestResult:
    """Result of a single parallel fan-out request.

    Attributes:
        sub_latencies: Individual latency (ms) for each sub-service call.
        total_latency: Observed end-to-end latency (ms) = max of sub-latencies.
        slowest_index: Index of the sub-service that determined total latency.
    """

    sub_latencies: list[float] = field(default_factory=list)
    total_latency: float = 0.0
    slowest_index: int = 0


async def simulate_parallel_request(
    num_sub_services: int = 10,
    **service_kwargs,
) -> ParallelRequestResult:
    """Simulate a fan-out parent request with *num_sub_services* parallel calls.

    All sub-service coroutines are launched concurrently via
    :func:`asyncio.gather`.  The total observed latency is the maximum of all
    individual sub-latencies.

    Args:
        num_sub_services: Number of parallel sub-service calls.
        **service_kwargs: Forwarded to :func:`simulate_service`.

    Returns:
        A :class:`ParallelRequestResult` with per-sub-service latencies and
        the total (max) latency.
    """
    sub_latencies: list[float] = list(
        await asyncio.gather(
            *(simulate_service(**service_kwargs) for _ in range(num_sub_services))
        )
    )
    total_latency = max(sub_latencies)
    slowest_index = sub_latencies.index(total_latency)
    return ParallelRequestResult(
        sub_latencies=sub_latencies,
        total_latency=total_latency,
        slowest_index=slowest_index,
    )


async def run_parallel_simulation(
    num_parent_requests: int = 1_000,
    num_sub_services: int = 10,
    concurrency: int = 50,
    **service_kwargs,
) -> list[ParallelRequestResult]:
    """Run *num_parent_requests* parallel fan-out simulations.

    Args:
        num_parent_requests: Number of parent requests to simulate.
        num_sub_services: Sub-service fan-out width per parent request.
        concurrency: Maximum concurrent parent requests.
        **service_kwargs: Forwarded to :func:`simulate_service`.

    Returns:
        List of :class:`ParallelRequestResult` for every parent request.
    """
    semaphore = asyncio.Semaphore(concurrency)

    async def _bounded_call() -> ParallelRequestResult:
        async with semaphore:
            return await simulate_parallel_request(
                num_sub_services=num_sub_services, **service_kwargs
            )

    return list(
        await asyncio.gather(*(_bounded_call() for _ in range(num_parent_requests)))
    )
