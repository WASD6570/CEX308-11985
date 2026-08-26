"""Inventory recurrence and balance audit."""

from collections.abc import Iterable
from dataclasses import dataclass
from math import isfinite
from numbers import Real

from .ingestion import SourceRow


@dataclass(frozen=True)
class Movement:
    source_row: int
    event_order: int
    date_raw: object
    purchase: float
    sale: float
    purchase_recorded: bool
    sale_recorded: bool
    original_balance: float | None
    corrected_balance: float
    balance_delta: float | None
    movement_kind: str


@dataclass(frozen=True)
class AverageStockEstimate:
    mean: float
    n: int


@dataclass(frozen=True)
class InventoryAudit:
    opening_inventory: float
    movements: tuple[Movement, ...]
    issue_rows: tuple[int, ...]


def _recorded_quantity(value: object, *, source_row: int, field: str) -> tuple[bool, float]:
    if value is None:
        return False, 0.0
    if isinstance(value, bool) or not isinstance(value, Real):
        raise ValueError(  # noqa: TRY004 - domain validation uses one public error type
            f"row {source_row} {field} must be a nonnegative finite number"
        )
    quantity = float(value)
    if not isfinite(quantity) or quantity < 0:
        raise ValueError(f"row {source_row} {field} must be a nonnegative finite number")
    return True, quantity


def audit_inventory(rows: Iterable[SourceRow]) -> InventoryAudit:
    """Recompute I_t = I_(t-1) + purchase - sale for rows 16–51."""
    row_map = {row.source_row: row for row in rows}
    opening = float(row_map[15].balance_cached)
    running = opening
    movements: list[Movement] = []
    issues: list[int] = []
    for event_order, source_row in enumerate(range(16, 52), start=1):
        row = row_map[source_row]
        purchase_recorded, purchase = _recorded_quantity(
            row.purchase_raw, source_row=source_row, field="purchase"
        )
        sale_recorded, sale = _recorded_quantity(
            row.sale_raw, source_row=source_row, field="sale"
        )
        if not purchase_recorded and not sale_recorded:
            raise ValueError(f"row {source_row} purchase and sale are both missing")
        running = running + purchase - sale
        original = None if row.balance_cached is None else float(row.balance_cached)
        delta = None if original is None else original - running
        if original is None or delta != 0:
            issues.append(source_row)
        if purchase_recorded and sale_recorded:
            kind = "mixed"
        elif purchase_recorded:
            kind = "purchase"
        else:
            kind = "sale"
        movements.append(
            Movement(
                source_row=source_row,
                event_order=event_order,
                date_raw=row.date_raw,
                purchase=purchase,
                sale=sale,
                purchase_recorded=purchase_recorded,
                sale_recorded=sale_recorded,
                original_balance=original,
                corrected_balance=running,
                balance_delta=delta,
                movement_kind=kind,
            )
        )
    return InventoryAudit(opening, tuple(movements), tuple(issues))


def estimate_average_stock(audit: InventoryAudit) -> AverageStockEstimate:
    """Return the requested stock mean and its number of included states."""
    values = [
        audit.opening_inventory,
        *(movement.corrected_balance for movement in audit.movements),
    ]
    return AverageStockEstimate(
        mean=sum(values) / len(values),
        n=len(values),
    )
