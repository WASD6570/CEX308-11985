"""Deterministic figures for the five mandatory TP requirements."""

from collections import Counter
from collections.abc import Sequence

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.figure import Figure

from .dates import DatePrecision, ResolvedDate
from .descriptive import SalesSummary
from .inventory import AverageStockEstimate, InventoryAudit


def make_required_tp_plot(
    audit: InventoryAudit,
    resolved_dates: Sequence[ResolvedDate],
    estimate: AverageStockEstimate,
) -> Figure:
    """Plot one point per movement using the approved date-display contract."""
    dates_by_row = {item.source_row: item for item in resolved_dates}
    points = [
        (movement, dates_by_row[movement.source_row])
        for movement in audit.movements
    ]

    figure, axes = plt.subplots(figsize=(13, 6.5), constrained_layout=True)
    for precision, marker, label in (
        (DatePrecision.EXACT, "o", "Saldo corregido · fecha exacta"),
        (DatePrecision.MONTH, "D", "Saldo corregido · precisión mensual"),
    ):
        selected = [(movement, item) for movement, item in points if item.precision is precision]
        axes.scatter(
            [item.plot_date for _, item in selected],
            [movement.corrected_balance for movement, _ in selected],
            marker=marker,
            s=42,
            label=label,
        )

    sale_points = [(movement, item) for movement, item in points if movement.sale_recorded]
    axes.scatter(
        [item.plot_date for _, item in sale_points],
        [movement.sale for movement, _ in sale_points],
        marker="x",
        s=48,
        color="tab:orange",
        label="Ventas registradas",
    )

    repeated_dates = Counter(item.plot_date for _, item in points)
    for movement, item in points:
        if repeated_dates[item.plot_date] > 1:
            axes.annotate(
                f"fila {movement.source_row}",
                (item.plot_date, movement.corrected_balance),
                xytext=(4, 4),
                textcoords="offset points",
                fontsize=7,
            )

    axes.axhline(
        estimate.mean,
        color="tab:red",
        linestyle="--",
        linewidth=1.5,
        label=f"Stock promedio corregido: {estimate.mean:.2f}",
    )
    axes.set(title="Saldo corregido y ventas registradas por fecha", xlabel="Fecha", ylabel="Bolsas")
    axes.grid(alpha=0.25)
    axes.legend()
    figure.autofmt_xdate()
    return figure


def make_histogram(summary: SalesSummary) -> Figure:
    """Render the serialized six-bin Sturges histogram."""
    edges = np.asarray(summary.histogram_edges)
    widths = np.diff(edges)
    figure, axes = plt.subplots(figsize=(9, 5.5), constrained_layout=True)
    axes.bar(
        edges[:-1],
        summary.histogram_counts,
        width=widths,
        align="edge",
        edgecolor="black",
        color="tab:blue",
        alpha=0.75,
    )
    axes.set(
        title=f"Histograma de ventas registradas (Sturges, k={summary.histogram_bins})",
        xlabel="Ventas registradas (bolsas)",
        ylabel="Frecuencia",
    )
    axes.grid(axis="y", alpha=0.25)
    return figure
