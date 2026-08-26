"""Explicit, auditable date resolution for the mixed-format ledger."""

import calendar
import re
from collections import Counter
from collections.abc import Iterable
from dataclasses import dataclass
from datetime import date, datetime
from enum import Enum

from .ingestion import SourceRow


class DatePrecision(Enum):
    EXACT = "exact"
    MONTH = "month"


@dataclass(frozen=True)
class ResolvedDate:
    source_row: int
    period: str
    exact_date: date | None
    plot_date: date
    precision: DatePrecision
    status: str
    rationale: str


_PERIOD_BY_ROW = {
    16: "2023-03", 17: "2023-04", 18: "2023-04", 19: "2023-05",
    20: "2023-06", 21: "2023-07", 22: "2023-07", 23: "2023-08",
    24: "2023-08", 25: "2023-08", 26: "2023-09", 27: "2023-09",
    28: "2023-10", 29: "2023-10", 30: "2024-02", 31: "2024-05",
    32: "2024-07", 33: "2024-08", 34: "2024-09", 35: "2024-09",
    36: "2024-10", 37: "2024-10", 38: "2024-11", 39: "2024-11",
    40: "2024-11", 41: "2024-11", 42: "2024-12", 43: "2024-12",
    44: "2024-12", 45: "2025-01", 46: "2025-02", 47: "2025-03",
    48: "2025-04", 49: "2025-05", 50: "2025-06", 51: "2025-07",
}


def _is_month_format(number_format: str) -> bool:
    normalized = number_format.lower().replace("\\", "")
    return "mmm" in normalized and "yy" in normalized


_SPANISH_MONTHS = {
    "ENERO": 1,
    "FEBRERO": 2,
    "MARZO": 3,
    "ABRIL": 4,
    "MAYO": 5,
    "JUNIO": 6,
    "JULIO": 7,
    "AGOSTO": 8,
    "SET": 9,
    "SETIEMBRE": 9,
    "SEPTIEMBRE": 9,
    "OCTUBRE": 10,
    "NOVIEMBRE": 11,
    "DICIEMBRE": 12,
}
_TEXT_CLUE = re.compile(r"^([A-ZÁÉÍÓÚÑ]+)(?:\s+(\d{2}|\d{4}))?$")


def _validate_clue(row: SourceRow, clue: object, period: str) -> date | None:
    """Validate one nonempty date clue and return an exact date when it supplies one."""
    expected_year, expected_month = (int(part) for part in period.split("-"))
    if isinstance(clue, datetime):
        clue_period = clue.strftime("%Y-%m")
        if clue_period != period:
            raise ValueError(
                f"row {row.source_row} date clue {clue_period} conflicts with expected period {period}"
            )
        return None if _is_month_format(row.date_number_format) else clue.date()
    if isinstance(clue, date):
        clue_period = clue.strftime("%Y-%m")
        if clue_period != period:
            raise ValueError(
                f"row {row.source_row} date clue {clue_period} conflicts with expected period {period}"
            )
        return clue
    if isinstance(clue, str):
        label = clue.strip().upper()
        match = _TEXT_CLUE.fullmatch(label)
        if match is None or match.group(1) not in _SPANISH_MONTHS:
            raise ValueError(f"row {row.source_row} has unrecognized date text {clue!r}")
        clue_month = _SPANISH_MONTHS[match.group(1)]
        if clue_month != expected_month:
            raise ValueError(
                f"row {row.source_row} text month conflicts with expected period {period}"
            )
        year_label = match.group(2)
        if year_label is not None:
            clue_year = int(year_label)
            if len(year_label) == 2:
                clue_year += 2000
            if clue_year != expected_year:
                raise ValueError(
                    f"row {row.source_row} text year conflicts with expected period {period}"
                )
        return None
    raise ValueError(f"row {row.source_row} has unrecognized date clue {clue!r}")


def resolve_dates(rows: Iterable[SourceRow]) -> list[ResolvedDate]:
    """Validate all source clues and apply the documented row-to-period decisions."""
    source_rows = list(rows)
    row_counts = Counter(row.source_row for row in source_rows)
    duplicates = sorted(source_row for source_row, count in row_counts.items() if count > 1)
    if duplicates:
        raise ValueError(f"duplicate source rows: {duplicates}")

    required = set(_PERIOD_BY_ROW)
    supplied = set(row_counts)
    unknown = sorted(supplied - required)
    if unknown:
        raise ValueError(f"unknown source rows: {unknown}")
    missing = sorted(required - supplied)
    if missing:
        raise ValueError(f"missing required source rows: {missing}")

    results: list[ResolvedDate] = []
    for row in source_rows:
        period = _PERIOD_BY_ROW[row.source_row]
        year, month = (int(part) for part in period.split("-"))
        clues: list[object] = []
        for clue in (row.date_raw, row.date_value):
            if clue is None or (isinstance(clue, str) and not clue.strip()):
                continue
            if clue not in clues:
                clues.append(clue)

        if not clues:
            if row.source_row != 42:
                raise ValueError(f"row {row.source_row} is missing a required source date clue")
            exact = None
            precision = DatePrecision.MONTH
            status = "documented_assumption"
            rationale = (
                "missing source date; documented December 2024 assumption, "
                "displayed at calendar month-end without inventing an exact day"
            )
        else:
            exact_clues = [
                exact_clue
                for clue in clues
                if (exact_clue := _validate_clue(row, clue, period)) is not None
            ]
            if len(set(exact_clues)) > 1:
                raise ValueError(f"row {row.source_row} has conflicting exact date clues")
            exact = exact_clues[0] if exact_clues else None
            precision = DatePrecision.EXACT if exact is not None else DatePrecision.MONTH
            status = "validated_source_clue"
            rationale = (
                "explicit Excel date interpreted as US mm/dd/yyyy"
                if exact is not None
                else "validated source month; displayed at calendar month-end"
            )

        plot_date = exact or date(year, month, calendar.monthrange(year, month)[1])
        results.append(
            ResolvedDate(
                source_row=row.source_row,
                period=period,
                exact_date=exact,
                plot_date=plot_date,
                precision=precision,
                status=status,
                rationale=rationale,
            )
        )
    return results
