from pathlib import Path

from inferencia_estadistica_tp2.provenance import fingerprint

WORKBOOK = Path(__file__).parents[1] / "data" / "raw" / "bolsas-de-fibra.xlsx"


def test_fingerprint_identifies_immutable_local_workbook() -> None:
    result = fingerprint(WORKBOOK)

    assert result.path == "data/raw/bolsas-de-fibra.xlsx"
    assert result.sha256 == "240f403b1c5755b6fdd5082ad4c3b720358eafa7f6475508405d9f9773277f85"
    assert result.size_bytes > 0
