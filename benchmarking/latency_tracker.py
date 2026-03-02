"""LatencyTracker: collects request durations and computes percentile statistics."""

from __future__ import annotations

from typing import Sequence

import numpy as np


class LatencyTracker:
    """Accumulates latency samples (in milliseconds) and reports percentiles.

    Example::

        tracker = LatencyTracker()
        tracker.record(12.3)
        tracker.record(45.6)
        stats = tracker.summary()
        print(stats)
    """

    def __init__(self) -> None:
        self._samples: list[float] = []

    # ------------------------------------------------------------------
    # Data ingestion
    # ------------------------------------------------------------------

    def record(self, duration_ms: float) -> None:
        """Record a single latency sample (milliseconds)."""
        self._samples.append(duration_ms)

    def record_many(self, durations_ms: Sequence[float]) -> None:
        """Record multiple latency samples at once."""
        self._samples.extend(durations_ms)

    # ------------------------------------------------------------------
    # Statistics
    # ------------------------------------------------------------------

    @property
    def count(self) -> int:
        """Number of recorded samples."""
        return len(self._samples)

    def percentile(self, p: float) -> float:
        """Return the *p*-th percentile (0–100) of recorded samples.

        Args:
            p: Percentile value between 0 and 100 (e.g. 99.9).

        Returns:
            The percentile value in milliseconds.

        Raises:
            ValueError: If no samples have been recorded.
        """
        if not self._samples:
            raise ValueError("No samples recorded yet.")
        return float(np.percentile(self._samples, p))

    def summary(self) -> dict[str, float]:
        """Return a dict with key percentile statistics.

        Keys: ``count``, ``min``, ``mean``, ``p50``, ``p75``,
        ``p95``, ``p99``, ``p99_9``, ``max``.
        """
        if not self._samples:
            raise ValueError("No samples recorded yet.")
        arr = np.asarray(self._samples)
        return {
            "count": float(len(arr)),
            "min": float(arr.min()),
            "mean": float(arr.mean()),
            "p50": float(np.percentile(arr, 50)),
            "p75": float(np.percentile(arr, 75)),
            "p95": float(np.percentile(arr, 95)),
            "p99": float(np.percentile(arr, 99)),
            "p99_9": float(np.percentile(arr, 99.9)),
            "max": float(arr.max()),
        }

    def samples(self) -> list[float]:
        """Return a copy of all recorded samples."""
        return list(self._samples)
