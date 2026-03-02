"""main.py – Benchmarking & Latency Analysis Demo

Runs a simulation of 10,000 requests and prints a summary report.  Also
demonstrates the tail-amplification effect with a parallel fan-out scenario
and saves a latency-distribution histogram to ``latency_distribution.png``.
"""

from __future__ import annotations

import asyncio
import os

from benchmarking.latency_tracker import LatencyTracker
from benchmarking.simulator import run_simulation
from benchmarking.parallel_engine import run_parallel_simulation
from benchmarking.visualization import plot_latency_distribution

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

NUM_REQUESTS = 10_000
CONCURRENCY = 200
NUM_PARENT_REQUESTS = 1_000
NUM_SUB_SERVICES = 10
OUTPUT_IMAGE = "latency_distribution.png"


# ---------------------------------------------------------------------------
# Report helpers
# ---------------------------------------------------------------------------

def _print_separator(char: str = "-", width: int = 60) -> None:
    print(char * width)


def _print_summary(label: str, stats: dict[str, float]) -> None:
    _print_separator()
    print(f" {label}")
    _print_separator()
    print(f"  Requests : {int(stats['count']):>10,}")
    print(f"  Min      : {stats['min']:>10.2f} ms")
    print(f"  Mean     : {stats['mean']:>10.2f} ms")
    print(f"  p50      : {stats['p50']:>10.2f} ms")
    print(f"  p75      : {stats['p75']:>10.2f} ms")
    print(f"  p95      : {stats['p95']:>10.2f} ms")
    print(f"  p99      : {stats['p99']:>10.2f} ms")
    print(f"  p99.9    : {stats['p99_9']:>10.2f} ms")
    print(f"  Max      : {stats['max']:>10.2f} ms")


# ---------------------------------------------------------------------------
# Main simulation
# ---------------------------------------------------------------------------

async def main() -> None:
    print()
    print("=" * 60)
    print("  Benchmarking & Latency Analysis Demo")
    print("=" * 60)

    # -----------------------------------------------------------------------
    # Part 1 – Single-service simulation (10,000 requests)
    # -----------------------------------------------------------------------
    print(f"\n[1/3] Running {NUM_REQUESTS:,} single-service requests "
          f"(concurrency={CONCURRENCY}) …")

    latencies = await run_simulation(
        num_requests=NUM_REQUESTS,
        concurrency=CONCURRENCY,
    )

    tracker = LatencyTracker()
    tracker.record_many(latencies)
    _print_summary("Single-Service Latency Report", tracker.summary())

    # -----------------------------------------------------------------------
    # Part 2 – Parallel fan-out (tail-amplification)
    # -----------------------------------------------------------------------
    print(f"\n[2/3] Running {NUM_PARENT_REQUESTS:,} parallel fan-out requests "
          f"({NUM_SUB_SERVICES} sub-services each) …")

    results = await run_parallel_simulation(
        num_parent_requests=NUM_PARENT_REQUESTS,
        num_sub_services=NUM_SUB_SERVICES,
        concurrency=50,
    )

    parallel_tracker = LatencyTracker()
    for r in results:
        parallel_tracker.record(r.total_latency)

    _print_summary(
        f"Parallel Fan-out Report  (N={NUM_SUB_SERVICES} sub-services)",
        parallel_tracker.summary(),
    )
    _print_separator()
    print(
        "  NOTE: p99 of the fan-out is higher than the single-service p99\n"
        "  because the total latency = max(sub-latencies).  Even a small\n"
        "  tail probability compounds across sub-services.\n"
    )

    # -----------------------------------------------------------------------
    # Part 3 – Visualization
    # -----------------------------------------------------------------------
    print(f"[3/3] Saving latency distribution histogram → {OUTPUT_IMAGE} …")

    fig = plot_latency_distribution(
        latencies,
        title=f"Latency Distribution ({NUM_REQUESTS:,} requests)",
        output_path=OUTPUT_IMAGE,
    )
    fig.clf()

    if os.path.exists(OUTPUT_IMAGE):
        print(f"  ✓ Histogram saved to {OUTPUT_IMAGE}")

    print("\nDone.\n")


if __name__ == "__main__":
    asyncio.run(main())
