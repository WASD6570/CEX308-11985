from dataclasses import replace
from datetime import UTC, date, datetime
from pathlib import Path

import pytest

from inferencia_estadistica_tp2.dates import DatePrecision, resolve_dates
from inferencia_estadistica_tp2.ingestion import load_source_rows

WORKBOOK = Path(__file__).parents[1] / "data" / "raw" / "bolsas-de-fibra.xlsx"


def test_resolve_dates_uses_exact_days_and_month_end_for_month_precision() -> None:
    source_rows = load_source_rows(WORKBOOK)[2:38]
    resolved = {item.source_row: item for item in resolve_dates(source_rows)}

    assert len(resolved) == 36
    assert resolved[17].precision is DatePrecision.EXACT
    assert resolved[17].plot_date == date(2023, 4, 18)
    assert resolved[16].precision is DatePrecision.MONTH
    assert resolved[16].plot_date == date(2023, 3, 31)
    assert resolved[30].period == "2024-02"
    assert resolved[42].period == "2024-12"
    assert resolved[42].precision is DatePrecision.MONTH
    assert resolved[42].exact_date is None
    assert resolved[42].status == "documented_assumption"
    assert "missing source date" in resolved[42].rationale
    assert resolved[51].plot_date == date(2025, 7, 1)


def _movement_rows():
    return load_source_rows(WORKBOOK)[2:38]


def test_month_formatted_datetime_must_match_expected_period() -> None:
    rows = _movement_rows()
    conflicting_month = datetime(2023, 4, 1, tzinfo=UTC)
    rows[0] = replace(rows[0], date_raw=conflicting_month, date_value=conflicting_month)

    with pytest.raises(ValueError, match=r"row 16.*2023-04.*expected period 2023-03"):
        resolve_dates(rows)


@pytest.mark.parametrize("label", ["OCTUBER", "SETIEMBR", "OCTUBRE 24"])
def test_text_date_clues_must_be_recognized_and_consistent(label: str) -> None:
    rows = _movement_rows()
    rows[19] = replace(rows[19], date_raw=label, date_value=label)

    with pytest.raises(ValueError, match=r"row 35"):
        resolve_dates(rows)


def test_set_abbreviation_with_two_digit_year_is_accepted_as_september_2024() -> None:
    resolved = {item.source_row: item for item in resolve_dates(_movement_rows())}

    assert resolved[34].period == "2024-09"
    assert resolved[34].precision is DatePrecision.MONTH


def test_duplicate_source_rows_are_rejected() -> None:
    rows = _movement_rows()
    rows[-1] = replace(rows[-1], source_row=50)

    with pytest.raises(ValueError, match=r"duplicate source rows.*50"):
        resolve_dates(rows)


def test_missing_required_source_rows_are_rejected() -> None:
    rows = _movement_rows()

    with pytest.raises(ValueError, match=r"missing required source rows.*51"):
        resolve_dates(rows[:-1])


def test_unknown_source_rows_are_rejected() -> None:
    rows = _movement_rows()
    rows[-1] = replace(rows[-1], source_row=99)

    with pytest.raises(ValueError, match=r"unknown source rows.*99"):
        resolve_dates(rows)
