from dataclasses import replace
from pathlib import Path

from inferencia_estadistica_tp2.descriptive import summarize_sales
from inferencia_estadistica_tp2.ingestion import load_source_rows
from inferencia_estadistica_tp2.inventory import audit_inventory

WORKBOOK = Path(__file__).parents[1] / "data" / "raw" / "bolsas-de-fibra.xlsx"


def test_summarize_sales_uses_only_22_recorded_nonempty_sales() -> None:
    audit = audit_inventory(load_source_rows(WORKBOOK))

    summary = summarize_sales(audit.movements)

    assert summary.n == 22
    assert summary.total == 47528
    assert summary.mean == 2160.3636363636365
    assert summary.median == 2180.5
    assert summary.mode == 420
    assert summary.mode_frequency == 2
    assert round(summary.sample_sd, 6) == 955.204368
    assert round(summary.population_sd, 6) == 933.242712
    assert summary.minimum == 420
    assert summary.maximum == 3544
    assert summary.histogram_bins == 6
    assert len(summary.histogram_edges) == 7
    assert sum(summary.histogram_counts) == 22


def test_summarize_sales_includes_explicit_zero_recorded_observation() -> None:
    audit = audit_inventory(load_source_rows(WORKBOOK))
    zero_sale = replace(audit.movements[0], sale=0, sale_recorded=True)

    summary = summarize_sales([zero_sale, *audit.movements])

    assert summary.n == 23
    assert summary.total == 47528
    assert summary.minimum == 0
