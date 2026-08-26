from dataclasses import replace
from pathlib import Path

import pytest

from inferencia_estadistica_tp2.ingestion import load_source_rows
from inferencia_estadistica_tp2.inventory import audit_inventory, estimate_average_stock

WORKBOOK = Path(__file__).parents[1] / "data" / "raw" / "bolsas-de-fibra.xlsx"


def test_audit_inventory_recomputes_entire_chain_in_source_order() -> None:
    audit = audit_inventory(load_source_rows(WORKBOOK))
    by_row = {movement.source_row: movement for movement in audit.movements}

    assert audit.opening_inventory == 3396
    assert len(audit.movements) == 36
    assert audit.issue_rows[0] == 34
    assert by_row[34].corrected_balance == 4956
    assert by_row[35].corrected_balance == 3443
    assert by_row[35].balance_delta == -2520
    assert by_row[51].corrected_balance == 3748
    assert 52 not in by_row


def test_estimate_average_stock_includes_opening_and_corrected_closings() -> None:
    audit = audit_inventory(load_source_rows(WORKBOOK))

    estimate = estimate_average_stock(audit)

    assert estimate.n == 37
    assert estimate.mean == 4112.513513513513
    assert round(estimate.mean, 2) == 4112.51


def test_audit_rejects_movement_with_both_quantities_missing() -> None:
    rows = load_source_rows(WORKBOOK)
    rows[2] = replace(rows[2], purchase_raw=None, sale_raw=None)

    with pytest.raises(ValueError, match=r"row 16.*purchase and sale are both missing"):
        audit_inventory(rows)


@pytest.mark.parametrize("field", ["purchase_raw", "sale_raw"])
@pytest.mark.parametrize("bad_value", [True, "12", float("nan"), float("inf"), -1])
def test_audit_rejects_invalid_recorded_quantities(field: str, bad_value: object) -> None:
    rows = load_source_rows(WORKBOOK)
    replacement = {field: bad_value}
    rows[2] = replace(rows[2], **replacement)

    with pytest.raises(ValueError, match=rf"row 16.*{field.removesuffix('_raw')}"):
        audit_inventory(rows)


def test_audit_preserves_explicit_zero_as_a_recorded_sale() -> None:
    rows = load_source_rows(WORKBOOK)
    rows[3] = replace(rows[3], sale_raw=0)

    movement = audit_inventory(rows).movements[1]

    assert movement.sale == 0
    assert movement.sale_recorded is True
    assert movement.purchase_recorded is True
