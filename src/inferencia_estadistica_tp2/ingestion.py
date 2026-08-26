"""Lossless extraction of the assignment ledger from two workbook views."""

from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any

from openpyxl import load_workbook


@dataclass(frozen=True)
class SourceRow:
    source_sheet: str
    source_row: int
    date_raw: Any
    date_value: Any
    date_type: str
    date_number_format: str
    remittance_raw: Any
    purchase_raw: Any
    sale_raw: Any
    balance_formula: Any
    balance_cached: Any


def load_source_rows(path: Path, *, sheet: str = "Hoja1") -> list[SourceRow]:
    """Read rows 14–52 while retaining formula and cached-value evidence."""
    formula_book = load_workbook(path, data_only=False, read_only=False)
    try:
        cached_book = load_workbook(path, data_only=True, read_only=False)
        try:
            formula_sheet = formula_book[sheet]
            cached_sheet = cached_book[sheet]
            rows: list[SourceRow] = []
            for source_row in range(14, 53):
                date_cell = formula_sheet.cell(source_row, 1)
                value = date_cell.value
                rows.append(
                    SourceRow(
                        source_sheet=sheet,
                        source_row=source_row,
                        date_raw=value,
                        date_value=value,
                        date_type=(
                            "datetime" if isinstance(value, datetime) else type(value).__name__
                        ),
                        date_number_format=date_cell.number_format,
                        remittance_raw=formula_sheet.cell(source_row, 2).value,
                        purchase_raw=formula_sheet.cell(source_row, 3).value,
                        sale_raw=formula_sheet.cell(source_row, 4).value,
                        balance_formula=formula_sheet.cell(source_row, 5).value,
                        balance_cached=cached_sheet.cell(source_row, 5).value,
                    )
                )
            return rows
        finally:
            cached_book.close()
    finally:
        formula_book.close()
