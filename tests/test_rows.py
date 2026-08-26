from inferencia_estadistica_tp2.rows import RowKind, classify_source_row


def test_classify_source_row_separates_nonhomogeneous_ledger_rows() -> None:
    assert classify_source_row(14) is RowKind.HEADER
    assert classify_source_row(15) is RowKind.OPENING
    assert all(classify_source_row(row) is RowKind.MOVEMENT for row in range(16, 52))
    assert classify_source_row(52) is RowKind.TRAILING_SUMMARY
