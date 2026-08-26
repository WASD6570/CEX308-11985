"""Generate the reader-oriented TP2 notebook from tested package functions."""

from pathlib import Path

import nbformat
from nbformat.v4 import new_code_cell, new_markdown_cell, new_notebook


def build_notebook(output: Path) -> Path:
    """Write the TP-first notebook; domain calculations remain in package modules."""
    cells = [
        new_markdown_cell(
            """# Inferencia Estadística · TP2 — Inventario de bolsas de fibra

## Respuesta directa a la consigna

Este cuaderno responde primero los cinco puntos obligatorios. Las correcciones se realizan en una vista derivada: la planilla original no se modifica.

**Convenciones visuales:** **HECHO OBSERVADO**, **DECISIÓN**, **CORRECCIÓN DE PLANILLA**, **SUPUESTO** y **ACLARACIÓN**.

### Símbolos

- $I_t$: saldo de inventario luego del movimiento $t$, en bolsas.
- $Q_t$: compra registrada en el movimiento $t$, en bolsas.
- $V_t$: venta registrada en el movimiento $t$, en bolsas.
- $\\bar I$: promedio de los estados de inventario incluidos.
- $\\bar x$: promedio de ventas registradas.
- $s$: desviación estándar muestral, con denominador $n-1$.

> **Nota para quien lee:** las ventas se usan como aproximación observable de la demanda. La planilla no registra pedidos no atendidos, por lo que $V_t=D_t$ es un supuesto y no una propiedad demostrada por los datos.
"""
        ),
        new_code_cell(
            """from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
from IPython.display import display

from inferencia_estadistica_tp2.dates import resolve_dates
from inferencia_estadistica_tp2.descriptive import summarize_sales
from inferencia_estadistica_tp2.ingestion import load_source_rows
from inferencia_estadistica_tp2.inventory import audit_inventory, estimate_average_stock
from inferencia_estadistica_tp2.plotting import make_histogram, make_required_tp_plot
from inferencia_estadistica_tp2.provenance import fingerprint

ROOT = Path.cwd()
if not (ROOT / "data" / "raw" / "bolsas-de-fibra.xlsx").exists():
    ROOT = ROOT.parent
WORKBOOK = ROOT / "data" / "raw" / "bolsas-de-fibra.xlsx"
FIGURES = ROOT / "reports" / "figures"
PROCESSED = ROOT / "data" / "processed"
FIGURES.mkdir(parents=True, exist_ok=True)
PROCESSED.mkdir(parents=True, exist_ok=True)

source = fingerprint(WORKBOOK)
rows = load_source_rows(WORKBOOK)
audit = audit_inventory(rows)
resolved_dates = resolve_dates(rows[2:38])
dates_by_row = {item.source_row: item for item in resolved_dates}
average_stock = estimate_average_stock(audit)
sales_summary = summarize_sales(audit.movements)
"""
        ),
        new_markdown_cell(
            """## 1. Copia de la planilla

**HECHO OBSERVADO.** Se descargó una copia local y se analiza `Hoja1!A14:E52`.

**DECISIÓN.** El archivo de `data/raw/` es inmutable. El hash permite identificar exactamente la fuente analizada.

**ACLARACIÓN.** El hash identifica la versión del archivo analizado, pero no garantiza la calidad de sus registros.
"""
        ),
        new_code_cell(
            """pd.DataFrame([{
    "archivo": source.path,
    "sha256": source.sha256,
    "tamaño_bytes": source.size_bytes,
    "hoja": "Hoja1",
    "rango": "A14:E52",
}])"""
        ),
        new_markdown_cell(
            """## 2. Control de fechas y saldo

### Fechas

**HECHO OBSERVADO.** La hoja mezcla fechas exactas, valores mostrados como `mmm-yy`, nombres de meses y una fecha ausente.

**DECISIONES Y POR QUÉ.**

- Las fechas explícitas se interpretan como formato estadounidense `mm/dd/yyyy`, tal como indica el formato de celda.
- Los valores `mmm-yy` tienen precisión mensual aunque Excel los almacene con día 1.
- Los nombres de mes heredan el año que conserva el orden cronológico entre los anclajes exactos.
- La fila 42, única sin pista de fecha, se asigna a diciembre de 2024 porque aparece después del cierre de noviembre y antes de movimientos exactos de diciembre; no se inventa un día exacto.
- Toda pista no vacía (fecha Excel o texto de mes en español) se valida contra la asignación documentada; una contradicción o formato no reconocido detiene el análisis.
- Los valores con precisión mensual se muestran en el último día del mes, sin afirmar que ese fue el día real de la transacción.
- Cada fila de movimiento se conserva como movimiento separado, incluso cuando comparte fecha o mes.

**SUPUESTO.** La asignación cronológica es la interpretación base más coherente, no un dato observado con precisión diaria.
"""
        ),
        new_code_cell(
            """date_rows = []
source_by_row = {row.source_row: row for row in rows}
for item in resolved_dates:
    raw = source_by_row[item.source_row]
    date_rows.append({
        "fila": item.source_row,
        "fecha_original": raw.date_raw,
        "formato_excel": raw.date_number_format,
        "periodo_interpretado": item.period,
        "fecha_para_grafico": item.plot_date,
        "precision": item.precision.value,
        "estado_fecha": item.status,
        "fundamento": item.rationale,
    })
dates_df = pd.DataFrame(date_rows)
dates_df.to_csv(PROCESSED / "fechas_revisadas.csv", index=False)
display(dates_df)"""
        ),
        new_markdown_cell(
            """### Saldo

**Regla de cálculo.** Para cada movimiento, respetando el orden original de las filas:

$$I_t=I_{t-1}+Q_t-V_t$$

**CORRECCIÓN DE PLANILLA.** La primera falla aparece en la fila 34: la compra de 2520 bolsas no se incorpora correctamente a la cadena. El saldo corregido es 4956 en la fila 34, 3443 en la fila 35 y 3748 al finalizar la fila 51. El valor original final, 1228, está subestimado en 2520 bolsas.

**DECISIÓN.** Se recalcula toda la cadena; no se corrige únicamente una celda. La fila 52 se excluye porque repite el saldo sin representar un movimiento.
"""
        ),
        new_code_cell(
            """audit_rows = []
for movement in audit.movements:
    adjustment = (
        None
        if movement.original_balance is None
        else movement.corrected_balance - movement.original_balance
    )
    if movement.original_balance is None:
        control = "Saldo faltante"
    elif adjustment == 0:
        control = "Coincide"
    else:
        formatted_adjustment = f"{adjustment:,.0f}".replace(",", ".")
        control = f"Sumar {formatted_adjustment}"

    audit_rows.append({
        "source_row": movement.source_row,
        "plot_date": dates_by_row[movement.source_row].plot_date,
        "movement": movement.movement_kind,
        "quantity": movement.purchase if movement.purchase_recorded else movement.sale,
        "original_balance": movement.original_balance,
        "corrected_balance": movement.corrected_balance,
        "required_adjustment": adjustment,
        "control": control,
    })
audit_df = pd.DataFrame(audit_rows)
audit_df.to_csv(PROCESSED / "transacciones_auditadas.csv", index=False)

def format_bags(value, hide_zero=False):
    if pd.isna(value) or (hide_zero and value == 0):
        return "—"
    return f"{value:,.0f}".replace(",", ".")

review_table = audit_df.rename(columns={
    "source_row": "Fila",
    "plot_date": "Fecha para gráfico",
    "movement": "Movimiento",
    "quantity": "Cantidad",
    "original_balance": "Saldo en planilla",
    "corrected_balance": "Saldo recalculado",
    "required_adjustment": "Ajuste necesario",
    "control": "Control",
}).replace({"purchase": "Compra", "sale": "Venta", "mixed": "Compra y venta"})
for column in ["Cantidad", "Saldo en planilla", "Saldo recalculado"]:
    review_table[column] = review_table[column].map(format_bags)
review_table["Ajuste necesario"] = review_table["Ajuste necesario"].map(
    lambda value: format_bags(value, hide_zero=True)
)
display(review_table)
print(f"Primera fila con problema: {audit.issue_rows[0]}")
print(f"Saldo final corregido: {audit.movements[-1].corrected_balance:.0f} bolsas")"""
        ),
        new_markdown_cell(
            """## 3. Stock promedio

**Resultado — 4112.51 bolsas.** Se promedian 37 estados: el stock inicial más los 36 saldos corregidos posteriores a movimientos. La fila 52 se excluye porque no introduce un estado nuevo.

**ACLARACIÓN.** Es un promedio de los estados registrados, no un promedio ponderado por tiempo. Cada estado recibe el mismo peso aunque haya durado un período diferente.
"""
        ),
        new_code_cell(
            """stock_table = pd.DataFrame([{
    "estados_incluidos": "Apertura + 36 cierres corregidos",
    "n_estados": average_stock.n,
    "stock_promedio_bolsas": average_stock.mean,
}])
stock_table["stock_promedio_bolsas"] = stock_table["stock_promedio_bolsas"].round(2)
display(stock_table)"""
        ),
        new_markdown_cell(
            """## 4. Estadísticas de ventas e histograma

**Unidad de observación.** Cada celda registrada (no vacía) de la columna de ventas. La política de cantidades es no negativa: un cero explícito es una observación registrada y se incluiría, mientras que una celda vacía no lo es. En estos datos hay 22 ventas registradas y ninguna vale cero.

**DECISIÓN.** La desviación estándar principal es la muestral $s$ (`ddof=1`) porque los registros se usan para estimar un proceso. La desviación con denominador $n$ se informa como descripción alternativa del recorte finito.

**Nota para quien lee.** La moda 420 es válida, pero solo aparece dos veces; por sí sola es una señal débil de valor “típico”. El histograma usa Sturges: $k=\\lceil1+\\log_2(22)\\rceil=6$, evitando elegir intervalos según una forma visual preferida.
"""
        ),
        new_code_cell(
            """sales_table = pd.DataFrame([{
    "n": sales_summary.n,
    "suma": sales_summary.total,
    "promedio": sales_summary.mean,
    "desviacion_muestral": sales_summary.sample_sd,
    "desviacion_poblacional_descriptiva": sales_summary.population_sd,
    "mediana": sales_summary.median,
    "moda": sales_summary.mode,
    "frecuencia_moda": sales_summary.mode_frequency,
    "minimo": sales_summary.minimum,
    "maximo": sales_summary.maximum,
    "bins_sturges": sales_summary.histogram_bins,
}])
numeric_columns = sales_table.select_dtypes(include="number").columns
sales_table[numeric_columns] = sales_table[numeric_columns].round(2)
display(sales_table)

histogram = make_histogram(sales_summary)
histogram.savefig(FIGURES / "histograma_ventas.png", dpi=160, bbox_inches="tight")
plt.show()"""
        ),
        new_markdown_cell(
            """## 5. Gráfico solicitado

**Eje de abscisas:** fecha exacta cuando existe; cierre de mes como posición visual para registros de precisión mensual.

**Eje de ordenadas:** saldo corregido y ventas registradas, ambos en bolsas.

La línea horizontal marca el stock promedio de **4112.51 bolsas**. Los 36 saldos corregidos y las ventas registradas se muestran como marcadores sin líneas entre movimientos: no se conectan puntos cuya posición temporal combina fechas exactas y cierres de mes artificiales. Los saldos usan marcadores distintos para fecha exacta y precisión mensual. Cada fila conserva su observación; cuando varias filas comparten la misma posición de fecha, se anotan sus números de fila.

**ACLARACIÓN.** Posicionar un registro mensual al cierre del mes no convierte su fecha en exacta. Los períodos sin registros se mantienen como datos ausentes; no se transforman en ventas cero.
"""
        ),
        new_code_cell(
            """required_figure = make_required_tp_plot(audit, resolved_dates, average_stock)
required_figure.savefig(FIGURES / "saldo_ventas_por_fecha.png", dpi=160, bbox_inches="tight")
plt.show()"""
        ),
        new_markdown_cell(
            """## Conclusión directa

1. La copia local fue identificada y preservada sin modificaciones.
2. Las fechas se normalizaron con formato US y supuestos de precisión explícitos; el saldo original falla desde la fila 34.
3. El stock promedio es **4112.51 bolsas**, calculado sobre el stock inicial y los 36 cierres corregidos.
4. Para 22 ventas: promedio **2160.36**, desviación muestral **955.20**, mediana **2180.5** y moda **420** (frecuencia 2).
5. El gráfico requerido muestra fechas, saldo corregido, ventas y la línea de stock promedio.

Los resultados describen los registros disponibles. No prueban que las ventas sean iguales a toda la demanda ni que los meses ausentes tengan actividad cero.
"""
        ),
    ]
    notebook = new_notebook(
        cells=cells,
        metadata={
            "kernelspec": {
                "display_name": "Python (.venv)",
                "language": "python",
                "name": "python3",
            },
            "language_info": {"name": "python", "version": "3.12"},
        },
    )
    output.parent.mkdir(parents=True, exist_ok=True)
    nbformat.write(notebook, output)
    return output


def build_colab_notebook(output: Path) -> Path:
    """Build the TP notebook with a public GitHub bootstrap cell for Colab."""
    build_notebook(output)
    notebook = nbformat.read(output, as_version=4)
    setup = new_code_cell(
        """import importlib.util
import os
import subprocess
import sys
from pathlib import Path

REPOSITORY = "https://github.com/WASD6570/CEX308-11985.git"
PROJECT = Path("/content/CEX308-11985")

if not PROJECT.exists():
    subprocess.run(
        ["git", "clone", "--depth", "1", REPOSITORY, str(PROJECT)],
        check=True,
    )

required_packages = {
    "matplotlib": "matplotlib>=3.9",
    "openpyxl": "openpyxl>=3.1",
    "pandas": "pandas>=2.2",
}
missing_packages = [
    requirement
    for module, requirement in required_packages.items()
    if importlib.util.find_spec(module) is None
]
if missing_packages:
    subprocess.run(
        [sys.executable, "-m", "pip", "install", "-q", *missing_packages],
        check=True,
    )

sys.path.insert(0, str(PROJECT / "src"))
os.chdir(PROJECT)
print(f"Proyecto preparado en: {PROJECT}")"""
    )
    notebook.cells.insert(1, setup)
    notebook.metadata.kernelspec.display_name = "Python 3 (Google Colab)"
    output.parent.mkdir(parents=True, exist_ok=True)
    nbformat.write(notebook, output)
    return output
