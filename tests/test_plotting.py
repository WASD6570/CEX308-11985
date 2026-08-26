from pathlib import Path

import matplotlib.dates as mdates

from inferencia_estadistica_tp2.dates import DatePrecision, resolve_dates
from inferencia_estadistica_tp2.descriptive import summarize_sales
from inferencia_estadistica_tp2.ingestion import load_source_rows
from inferencia_estadistica_tp2.inventory import audit_inventory, estimate_average_stock
from inferencia_estadistica_tp2.plotting import make_histogram, make_required_tp_plot

WORKBOOK = Path(__file__).parents[1] / "data" / "raw" / "bolsas-de-fibra.xlsx"


def test_required_tp_plot_uses_unconnected_movements_and_precision_encoding() -> None:
    rows = load_source_rows(WORKBOOK)
    audit = audit_inventory(rows)
    dates = resolve_dates(rows[2:38])
    estimate = estimate_average_stock(audit)

    figure = make_required_tp_plot(audit, dates, estimate)
    axes = figure.axes[0]

    assert axes.get_xlabel() == "Fecha"
    assert axes.get_ylabel() == "Bolsas"
    assert [line.get_label() for line in axes.lines] == [
        "Stock promedio corregido: 4112.51"
    ]
    assert list(axes.lines[0].get_ydata()) == [estimate.mean, estimate.mean]

    collections = {collection.get_label(): collection for collection in axes.collections}
    exact_label = "Saldo corregido · fecha exacta"
    month_label = "Saldo corregido · precisión mensual"
    assert exact_label in collections
    assert month_label in collections

    balance_points = {
        DatePrecision.EXACT: collections[exact_label].get_offsets(),
        DatePrecision.MONTH: collections[month_label].get_offsets(),
    }
    assert sum(len(points) for points in balance_points.values()) == 36
    assert all(collection.get_linestyle() == [(0.0, None)] for collection in axes.collections)

    plotted_by_row = {}
    for precision, points in balance_points.items():
        source_rows = [item.source_row for item in dates if item.precision is precision]
        plotted_by_row.update(dict(zip(source_rows, points, strict=True)))

    # Source order goes backward on the calendar at these mixed-precision transitions;
    # unconnected scatter points prevent a false chronological segment.
    assert plotted_by_row[24][0] == mdates.date2num(next(d.plot_date for d in dates if d.source_row == 24))
    assert plotted_by_row[25][0] < plotted_by_row[24][0]
    assert plotted_by_row[42][0] == mdates.date2num(next(d.plot_date for d in dates if d.source_row == 42))
    assert plotted_by_row[43][0] < plotted_by_row[42][0]

    marker_paths = {
        precision: points_collection.get_paths()[0].vertices.tolist()
        for precision, points_collection in (
            (DatePrecision.EXACT, collections[exact_label]),
            (DatePrecision.MONTH, collections[month_label]),
        )
    }
    assert marker_paths[DatePrecision.EXACT] != marker_paths[DatePrecision.MONTH]


def test_required_tp_plot_annotates_rows_that_share_a_plot_date() -> None:
    rows = load_source_rows(WORKBOOK)
    audit = audit_inventory(rows)
    dates = resolve_dates(rows[2:38])

    figure = make_required_tp_plot(audit, dates, estimate_average_stock(audit))

    annotations = {text.get_text() for text in figure.axes[0].texts}
    assert {"fila 38", "fila 39"} <= annotations


def test_histogram_uses_serialized_sturges_edges_and_counts() -> None:
    audit = audit_inventory(load_source_rows(WORKBOOK))
    summary = summarize_sales(audit.movements)

    figure = make_histogram(summary)
    axes = figure.axes[0]

    assert axes.get_xlabel() == "Ventas registradas (bolsas)"
    assert axes.get_ylabel() == "Frecuencia"
    assert len(axes.patches) == 6
