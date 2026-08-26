# Inferencia Estadística · TP2 — Inventario de bolsas de fibra

[![Abrir en Google Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/WASD6570/CEX308-11985/blob/main/notebooks/inferencia_estadistica_tp2_colab.ipynb)

Este repositorio contiene el notebook y el código usado para resolver el TP2 de Inferencia Estadística. El análisis trabaja sobre la planilla `bolsas-de-fibra.xlsx`, conserva el archivo original sin modificaciones y genera una vista auditada para responder la consigna.

## Qué incluye

El notebook sigue el orden del trabajo práctico:

1. identifica la planilla analizada;
2. revisa las fechas y recalcula el saldo de inventario movimiento por movimiento;
3. estima el stock promedio sobre el estado inicial y los cierres corregidos;
4. calcula las medidas descriptivas de las ventas y genera el histograma;
5. grafica el saldo corregido y las ventas en función de la fecha.

La lógica de cálculo está en `src/inferencia_estadistica_tp2/`. El notebook la utiliza sin duplicarla, y los casos principales están cubiertos por tests.

## Resultados principales

- Primer problema en la cadena de saldos: fila 34.
- Saldo final corregido: **3748 bolsas**.
- Stock promedio: **4112.51 bolsas** (apertura y 36 cierres, `n=37`).
- Ventas registradas: `n=22`.
- Promedio de ventas: **2160.36 bolsas**.
- Desviación estándar muestral: **955.20 bolsas**.
- Mediana: **2180.5 bolsas**.
- Moda: **420 bolsas**, con frecuencia 2.

## Archivo de datos

La planilla original se publica en el repositorio para que el notebook pueda ejecutarse directamente. Se encuentra en:

```text
data/raw/bolsas-de-fibra.xlsx
```

La identidad de la versión analizada se documenta mediante SHA-256:

```text
240f403b1c5755b6fdd5082ad4c3b720358eafa7f6475508405d9f9773277f85
```

Los CSV y gráficos generados no se versionan; se regeneran al ejecutar el notebook.

## Ejecución local

El proyecto usa Python 3.12 y [`uv`](https://docs.astral.sh/uv/) para administrar el entorno.

```bash
git clone https://github.com/WASD6570/CEX308-11985.git
cd CEX308-11985
uv sync --group dev
uv run pytest
uv run ruff check .
```

Luego, abrir:

```text
notebooks/inferencia_estadistica_tp2.ipynb
```

En VS Code se puede seleccionar `.venv/bin/python` como kernel y ejecutar **Run All**. El notebook crea nuevamente:

```text
data/processed/fechas_revisadas.csv
data/processed/transacciones_auditadas.csv
reports/figures/histograma_ventas.png
reports/figures/saldo_ventas_por_fecha.png
```

## Google Colab

Colab puede abrir el notebook desde GitHub y clonar el repositorio dentro de su runtime. El repositorio incluye la planilla, por lo que no es necesario cargar archivos manualmente. El badge ubicado al comienzo de este README abre la versión preparada para Colab.

## Estructura

```text
notebooks/                         Notebook del TP
src/inferencia_estadistica_tp2/   Funciones de carga, auditoría y gráficos
tests/                             Tests de los cálculos y transformaciones
data/raw/                          Planilla original utilizada por el TP
data/processed/                    Tablas generadas (ignoradas por Git)
reports/figures/                   Gráficos generados (ignorados por Git)
docs/                              Decisiones metodológicas
```

## Criterios metodológicos

- La planilla original se trata como entrada inmutable.
- El saldo se recalcula en el orden de las filas: `saldo anterior + compra - venta`.
- La fila 52 no se considera un movimiento porque repite el saldo final.
- Las fechas mensuales se muestran al cierre del mes solo como convención gráfica; no se les atribuye un día exacto.
- Los meses sin registros no se convierten en ventas cero.
- Las ventas observadas se usan como aproximación de demanda, ya que la planilla no registra pedidos no atendidos.
