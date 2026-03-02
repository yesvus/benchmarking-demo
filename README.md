# benchmarking-demo

A Python demo that simulates realistic service latency, computes percentile statistics, and illustrates the **tail-amplification effect** of parallel fan-out architectures.

## Overview

The demo runs three stages:

1. **Single-service simulation** – fires 10,000 async requests against a simulated service with a realistic long-tail latency distribution (fast path: 10–30 ms; ~1.5% of requests hit a slow path of 500 ms–2 s).
2. **Parallel fan-out** – fires 1,000 parent requests, each fanning out to 10 sub-services in parallel. Because the total latency equals `max(sub-latencies)`, tail events compound and p99 climbs noticeably.
3. **Visualization** – saves a latency-distribution histogram to `latency_distribution.png`.

## Project Structure

```
benchmarking-demo/
├── main.py                        # Entry point – runs the full demo
├── requirements.txt
├── benchmarking/
│   ├── latency_tracker.py         # LatencyTracker: percentile statistics
│   ├── simulator.py               # Async single-service simulator
│   ├── parallel_engine.py         # Fan-out engine (tail-amplification demo)
│   └── visualization.py           # Matplotlib histogram helper
└── tests/
    ├── test_latency_tracker.py
    ├── test_parallel_engine.py
    └── test_simulator.py
```

## Requirements

- Python 3.10+
- Dependencies listed in `requirements.txt`:
  - `numpy >= 1.24`
  - `matplotlib >= 3.7`
  - `pytest >= 7.4`
  - `pytest-asyncio >= 0.23`

## Getting Started

```bash
# 1. Create and activate a virtual environment
python -m venv .venv
source .venv/bin/activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run the demo
python main.py
```

Sample output:

```
============================================================
  Benchmarking & Latency Analysis Demo
============================================================

[1/3] Running 10,000 single-service requests (concurrency=200) …
------------------------------------------------------------
 Single-Service Latency Report
------------------------------------------------------------
  Requests :     10,000
  Min      :      10.00 ms
  Mean     :      49.23 ms
  p50      :      20.14 ms
  p75      :      24.89 ms
  p95      :     943.17 ms
  p99      :    1721.45 ms
  p99.9    :    1983.02 ms
  Max      :    1999.87 ms

[2/3] Running 1,000 parallel fan-out requests (10 sub-services each) …
...
[3/3] Saving latency distribution histogram → latency_distribution.png …
  ✓ Histogram saved to latency_distribution.png
```

## Running Tests

```bash
pytest
```

## Key Concepts

### Tail Latency

A small fraction of requests (here ~1.5%) experience dramatically higher latency due to events like GC pauses, network jitter, or resource contention. Even when p50 looks healthy, p99 and p99.9 can be orders of magnitude higher.

### Tail Amplification (Fan-out)

When a single request depends on N parallel sub-calls, the end-to-end latency is:

$$L_{\text{total}} = \max(L_1, L_2, \ldots, L_N)$$

The probability that **at least one** sub-call hits the tail grows with N:

$$P(\text{at least one tail}) = 1 - (1 - p_{\text{tail}})^N$$

With N=10 and $p_{\text{tail}}=0.015$, roughly **14%** of parent requests will be slowed by a tail event, significantly worsening observed p99.

## Module Reference

| Module                        | Description                                                                    |
| ----------------------------- | ------------------------------------------------------------------------------ |
| `LatencyTracker`              | Records latency samples and exposes `percentile(p)`, `summary()`               |
| `simulate_service()`          | Async coroutine simulating a single request with configurable tail probability |
| `run_simulation()`            | Batched runner for N requests at a given concurrency level                     |
| `simulate_parallel_request()` | Fan-out coroutine – returns `ParallelRequestResult` with per-sub latencies     |
| `run_parallel_simulation()`   | Batched runner for fan-out requests                                            |
| `plot_latency_distribution()` | Saves a Matplotlib histogram of the latency samples                            |
