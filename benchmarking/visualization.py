"""Visualization helpers for latency distributions.

Produces a histogram of latency samples annotated with vertical lines at the
p50, p95, and p99 percentiles.
"""

from __future__ import annotations

from typing import Sequence

import matplotlib
import matplotlib.pyplot as plt
import numpy as np

matplotlib.use("Agg")  # non-interactive backend; safe for scripts and CI


def plot_latency_distribution(
    samples: Sequence[float],
    *,
    title: str = "Latency Distribution",
    bins: int = 100,
    output_path: str | None = None,
) -> matplotlib.figure.Figure:
    """Plot a histogram of *samples* with p50 / p95 / p99 markers.

    Args:
        samples: Latency values in milliseconds.
        title: Figure title.
        bins: Number of histogram bins.
        output_path: If provided, the figure is saved to this path instead of
            being displayed interactively.  When *None* the figure is returned
            without saving.

    Returns:
        The :class:`~matplotlib.figure.Figure` object.
    """
    arr = np.asarray(samples)
    p50 = float(np.percentile(arr, 50))
    p95 = float(np.percentile(arr, 95))
    p99 = float(np.percentile(arr, 99))

    fig, ax = plt.subplots(figsize=(10, 5))
    log_bins = np.logspace(np.log10(max(arr.min(), 1e-3)), np.log10(arr.max()), bins)
    ax.hist(arr, bins=log_bins, color="steelblue", edgecolor="white", linewidth=0.4)
    ax.set_xscale("log")

    percentile_styles = [
        (p50, "p50", "green"),
        (p95, "p95", "orange"),
        (p99, "p99", "red"),
    ]
    for value, label, color in percentile_styles:
        ax.axvline(value, color=color, linestyle="--", linewidth=1.5,
                   label=f"{label} = {value:.1f} ms")

    ax.set_title(title, fontsize=14, fontweight="bold")
    ax.set_xlabel("Latency (ms)", fontsize=12)
    ax.set_ylabel("Request Count", fontsize=12)
    ax.legend(fontsize=10)
    fig.tight_layout()

    if output_path is not None:
        fig.savefig(output_path, dpi=150)

    return fig
