from pathlib import Path

import openpyxl


def test_package_imports() -> None:
    import inferencia_estadistica_tp2

    assert inferencia_estadistica_tp2.__all__ == []


def test_local_source_workbook_is_readable() -> None:
    workbook_path = Path(__file__).parents[1] / "data" / "raw" / "bolsas-de-fibra.xlsx"
    workbook = openpyxl.load_workbook(workbook_path, read_only=True, data_only=False)

    assert "Hoja1" in workbook.sheetnames
    assert workbook["Hoja1"]["A14"].value == "FECHA"
    assert workbook["Hoja1"]["E15"].value == 3396
