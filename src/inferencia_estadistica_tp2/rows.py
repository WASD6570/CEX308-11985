"""Semantic classification of source spreadsheet rows."""

from enum import Enum


class RowKind(Enum):
    HEADER = "header"
    OPENING = "opening"
    MOVEMENT = "movement"
    TRAILING_SUMMARY = "trailing_summary"


def classify_source_row(source_row: int) -> RowKind:
    if source_row == 14:
        return RowKind.HEADER
    if source_row == 15:
        return RowKind.OPENING
    if 16 <= source_row <= 51:
        return RowKind.MOVEMENT
    if source_row == 52:
        return RowKind.TRAILING_SUMMARY
    raise ValueError(f"row {source_row} is outside the audited ledger range 14:52")
