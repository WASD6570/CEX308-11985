# Decisiones metodológicas

## Alcance

El repositorio contiene únicamente el análisis descriptivo necesario para responder la consigna del TP2. No incluye inferencia adicional, simulaciones de políticas de inventario ni afirmaciones de optimización.

## Fuente y trazabilidad

- La planilla original se conserva sin modificaciones en `data/raw/` y se publica junto con el código para permitir la reproducción del análisis.
- Cada transformación mantiene la referencia a la fila de origen.
- La fila 14 es el encabezado, la 15 es el stock inicial, las filas 16 a 51 son movimientos y la fila 52 es un resumen sin movimiento nuevo.

## Fechas

- Las fechas completas se interpretan con formato estadounidense `mm/dd/yyyy`, de acuerdo con el formato de las celdas.
- Los valores `mmm-yy` y los nombres de mes conservan precisión mensual.
- La asignación de años mantiene el orden cronológico de la planilla.
- La fila 42 se interpreta como diciembre de 2024, sin inventar un día exacto.
- Para el gráfico, los registros de precisión mensual se ubican al cierre del mes como convención visual.

## Saldo de inventario

El saldo se recalcula en el orden original de los movimientos:

```text
saldo corregido = saldo anterior + compra - venta
```

La compra de 2520 bolsas de la fila 34 no queda incorporada correctamente en la cadena original. Por eso, a partir de esa fila los saldos almacenados quedan subestimados en 2520 bolsas.

## Stock promedio

El stock promedio es **4112.51 bolsas**. Se calcula con el stock inicial y los 36 cierres corregidos (`n=37`). La fila 52 se excluye porque no introduce un nuevo estado de inventario.

## Ventas

Las estadísticas se calculan sobre las 22 celdas no vacías de la columna de ventas. La desviación estándar principal usa el denominador muestral `n-1`; también se muestra la versión descriptiva con denominador `n`.

Los meses sin registros se mantienen como datos ausentes. No se reemplazan por cero ni se imputan valores.
