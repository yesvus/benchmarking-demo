"""Async service simulator with a realistic long-tail latency distribution.

Most requests complete in 10–30 ms (fast path).  Roughly 1–2 % of requests
experience a "tail" delay of 500 ms – 2 s to model GC pauses or network
jitter.
"""

from __future__ import annotations

import asyncio
import random


_TAIL_PROBABILITY: float = 0.015  # 1.5 % of requests hit the slow path


async def simulate_service(
    *,
    tail_probability: float = _TAIL_PROBABILITY,
    fast_min_ms: float = 10.0,
    fast_max_ms: float = 30.0,
    tail_min_ms: float = 500.0,
    tail_max_ms: float = 2000.0,
) -> float:
    """Simulate a single service request and return its latency in milliseconds.

    Args:
        tail_probability: Fraction of requests that hit the slow path (0–1).
        fast_min_ms: Lower bound of the fast-path latency range (ms).
        fast_max_ms: Upper bound of the fast-path latency range (ms).
        tail_min_ms: Lower bound of the tail-latency range (ms).
        tail_max_ms: Upper bound of the tail-latency range (ms).

    Returns:
        Observed latency in milliseconds.
    """
    if random.random() < tail_probability:
        duration_ms = random.uniform(tail_min_ms, tail_max_ms)
    else:
        duration_ms = random.uniform(fast_min_ms, fast_max_ms)

    await asyncio.sleep(duration_ms / 1_000)
    return duration_ms


async def run_simulation(
    num_requests: int = 10_000,
    concurrency: int = 100,
    **service_kwargs,
) -> list[float]:
    """Run *num_requests* simulated service calls and return all latencies.

    Requests are executed in batches of *concurrency* to avoid spawning tens
    of thousands of coroutines simultaneously.

    Args:
        num_requests: Total number of requests to simulate.
        concurrency: Maximum number of concurrent requests per batch.
        **service_kwargs: Forwarded to :func:`simulate_service`.

    Returns:
        List of latencies (ms) for every completed request.
    """
    latencies: list[float] = []
    semaphore = asyncio.Semaphore(concurrency)

    async def _bounded_call() -> float:
        async with semaphore:
            return await simulate_service(**service_kwargs)

    tasks = [_bounded_call() for _ in range(num_requests)]
    latencies = list(await asyncio.gather(*tasks))
    return latencies
