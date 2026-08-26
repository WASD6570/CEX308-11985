"""Descriptive statistics with explicit observation semantics."""

from collections import Counter
from collections.abc import Iterable
from dataclasses import dataclass
from math import ceil, log2
from statistics import mean, median, pstdev, stdev

import numpy as np

from .inventory import Movement


@dataclass(frozen=True)
class SalesSummary:
    n: int
    total: float
    mean: float
    median: float
    mode: float
    mode_frequency: int
    sample_sd: float
    population_sd: float
    minimum: float
    maximum: float
    histogram_bins: int
    histogram_edges: tuple[float, ...]
    histogram_counts: tuple[int, ...]


def summarize_sales(movements: Iterable[Movement]) -> SalesSummary:
    """Summarize recorded sales, including zero under the nonnegative quantity policy."""
    values = [float(movement.sale) for movement in movements if movement.sale_recorded]
    if len(values) < 2:
        raise ValueError("at least two recorded sales are required")

    frequencies = Counter(values)
    highest_frequency = max(frequencies.values())
    tied_modes = sorted(value for value, frequency in frequencies.items() if frequency == highest_frequency)
    bins = ceil(1 + log2(len(values)))
    counts, edges = np.histogram(values, bins=bins)

    return SalesSummary(
        n=len(values),
        total=sum(values),
        mean=mean(values),
        median=median(values),
        mode=tied_modes[0],
        mode_frequency=highest_frequency,
        sample_sd=stdev(values),
        population_sd=pstdev(values),
        minimum=min(values),
        maximum=max(values),
        histogram_bins=bins,
        histogram_edges=tuple(float(edge) for edge in edges),
        histogram_counts=tuple(int(count) for count in counts),
    )
