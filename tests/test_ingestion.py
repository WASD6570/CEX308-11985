from datetime import date
from pathlib import Path

from inferencia_estadistica_tp2.ingestion import load_source_rows

WORKBOOK = Path(__file__).parents[1] / "data" / "raw" / "bolsas-de-fibra.xlsx"


def test_load_source_rows_preserves_formulas_cached_values_and_formats() -> None:
    rows = load_source_rows(WORKBOOK)

    assert len(rows) == 39
    row16 = rows[2]
    assert row16.source_sheet == "Hoja1"
    assert row16.source_row == 16
    assert row16.date_value.date() == date(2023, 3, 1)
    assert row16.date_number_format == r"mmm\-yy"
    assert row16.balance_formula == "=E15+C16-D16"
    assert row16.balance_cached == 2072
    row34 = rows[20]
    assert row34.balance_formula is None
    assert row34.balance_cached is None
