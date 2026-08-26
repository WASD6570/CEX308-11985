from pathlib import Path

import nbformat

from inferencia_estadistica_tp2.notebook import build_colab_notebook, build_notebook


def test_build_notebook_contains_direct_answers_and_package_orchestration(tmp_path: Path) -> None:
    output = tmp_path / "tp2.ipynb"

    build_notebook(output)
    notebook = nbformat.read(output, as_version=4)
    markdown = "\n".join(cell.source for cell in notebook.cells if cell.cell_type == "markdown")
    code = "\n".join(cell.source for cell in notebook.cells if cell.cell_type == "code")

    assert "Respuesta directa a la consigna" in markdown
    for heading in (
        "1. Copia de la planilla",
        "2. Control de fechas y saldo",
        "3. Stock promedio",
        "4. Estadísticas de ventas e histograma",
        "5. Gráfico solicitado",
    ):
        assert heading in markdown
    assert "4112.51" in markdown

    assert "no se conectan" in markdown.lower()
    assert "marcadores distintos" in markdown.lower()
    assert "cero explícito" in markdown.lower()
    assert '"estado_fecha": item.status' in code
    assert '"movement": movement.movement_kind' in code
    assert '"required_adjustment": adjustment' in code
    assert "Saldo faltante" in code
    assert "Sumar {formatted_adjustment}" in code
    assert "format_bags" in code
    assert code.count("plt.show()") == 2
    assert "ACLARACIÓN" in markdown
    assert "Regla de cálculo" in markdown
    assert "inferencia_estadistica_tp2" in code
    assert ".style" not in code
    assert "/home/" not in code
    assert "correcciones del material" not in markdown.lower()


def test_build_colab_notebook_bootstraps_the_public_repository(tmp_path: Path) -> None:
    output = tmp_path / "tp2_colab.ipynb"

    build_colab_notebook(output)
    notebook = nbformat.read(output, as_version=4)
    setup = notebook.cells[1].source

    assert "https://github.com/WASD6570/CEX308-11985.git" in setup
    assert 'Path("/content/CEX308-11985")' in setup
    assert 'sys.path.insert(0, str(PROJECT / "src"))' in setup
    assert "bolsas-de-fibra.xlsx" in output.read_text(encoding="utf-8")
