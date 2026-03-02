"""A dead-simple latency tracker to understand the core idea."""

import random

# --------------------------------------------------------------------------
# 1. Collect some fake request durations (milliseconds)
# --------------------------------------------------------------------------

def fake_request() -> float:
    """95% of requests are fast (10-30ms), 5% are slow (500-1500ms)."""
    if random.random() < 0.05:   # 5% hit the slow path
        return random.uniform(500, 1500)
    return random.uniform(10, 30)

samples = [fake_request() for _ in range(1000)]

# --------------------------------------------------------------------------
# 2. Sort them – percentiles are just "what value is at position X%?"
# --------------------------------------------------------------------------

samples.sort()

def percentile(sorted_data: list[float], p: float) -> float:
    """Return the value below which p% of observations fall."""
    index = int(len(sorted_data) * p / 100)
    return sorted_data[index]

# --------------------------------------------------------------------------
# 3. Print the report
# --------------------------------------------------------------------------

print(f"Total requests : {len(samples)}")
print(f"Mean           : {sum(samples) / len(samples):.1f} ms  ← looks fine, right?")
print(f"p50            : {percentile(samples, 50):.1f} ms  ← typical user")
print(f"p95            : {percentile(samples, 95):.1f} ms  ← 1 in 20 users")
print(f"p99            : {percentile(samples, 99):.1f} ms  ← 1 in 100 users")
print(f"Max            : {samples[-1]:.1f} ms  ← worst case")

print()
print("Notice: mean hides the slow 5%. p95/p99 expose it.")
