# Propuesta técnica — Incorporación del Cuadro 15 del PDDU Cuauhtémoc a Aurora

**Estado:** PROPUESTA — NO EJECUTADA. Requiere autorización expresa antes de
cualquier DDL o carga. Documentada en J-22 (continuación), 27 de noviembre de 2026.

## 1. Alcance

Incorporar el Cuadro 15 (`leyes_cdmx/PDDU-CUAUHTÉMOC_cuadro_15.json`,
118 filas × 7 zonificaciones = 826 celdas) a la tabla `land_use_compatibility`
de Aurora, conservando su función jurídica propia y sin mezclar su
procedencia con la Tabla 22 del PPCU Hipódromo.

## 2. Incompatibilidades del esquema actual

| Elemento actual | Problema con el Cuadro 15 | Propuesta |
|---|---|---|
| `CHECK (zonificacion IN ('H','HC','HO','HM','HCS','E','EA'))` | El Cuadro 15 usa CB y no HCS | Ampliar el CHECK con `'CB'` (no eliminar HCS: la Tabla 22 lo usa) |
| Sin columna para notas | El Cuadro 15 tiene `notas_celda` por zona (10 notas, p. ej. `[1]`) | Columna `nota_celda JSONB NULL` (conserva textos y referencias literales) |
| `alias_busqueda JSONB NOT NULL DEFAULT '[]'` | El Cuadro 15 no trae aliases; el matching estructurado los usa | Carga inicial con `[actividad_original]` + revisión humana posterior de aliases (ver §5) |
| `SELECT` del retriever | No incluye `nota_celda` | Agregar `nota_celda` al `SELECT` de `_build_land_use_sql` (inocuo para la Tabla 22: devolvería NULL) |

El CHECK `needs_review = TRUE` y los estados literales del Cuadro 15
(`permitido`, `prohibido`, subconjunto de los cinco admitidos) no requieren
cambios.

## 3. DDL propuesto (NO EJECUTAR)

```sql
BEGIN;

ALTER TABLE land_use_compatibility
  DROP CONSTRAINT IF EXISTS land_use_compatibility_zonificacion_check;
ALTER TABLE land_use_compatibility
  ADD CONSTRAINT land_use_compatibility_zonificacion_check
  CHECK (zonificacion IN ('H','HC','HO','HM','HCS','CB','E','EA'));

ALTER TABLE land_use_compatibility
  ADD COLUMN IF NOT EXISTS nota_celda JSONB;

CREATE INDEX IF NOT EXISTS idx_luc_instrumento
  ON land_use_compatibility (documento_id, tabla_id, zonificacion, estado_original);

COMMIT;
```

Integridad: la clave `UNIQUE (documento_id, tabla_id, actividad_id, zonificacion)`
existente ya impide duplicados por instrumento (actividad_id = `fila_id`,
p. ej. `cuadro15_fila_003`). No se crean tablas nuevas.

## 4. Cambios de código asociados (ya preparados o menores)

- `scripts/load_land_use_compatibility.py`: `validate_cuadro15()` ya existe
  (modo `--cuadro-15`, solo validación); extenderlo para producción de CSV
  con `nota_celda` y rechazo explícito si falta la columna en la tabla.
- `retriever.py`: agregar `nota_celda` al `SELECT`; `_get_nota()` en
  `generar_respuesta.py` ya transmite `notas_celda`/`nota_celda` por zona.
- `resolve_instrumento()` y el SQL parametrizado ya existen desde J-22.

## 5. Estrategia de `alias_busqueda`

Opciones:

1. **Carga mínima (recomendada):** `alias_busqueda = [actividad_original]`
   por fila; el matching exacto por nombre funciona desde el día uno. Los
   aliases adicionales (sinónimos jurídicos, nombres coloquiales) requieren
   revisión humana y quedan como tarea separada (J-25 propuesto).
2. Matching difuso o `ILIKE` en el SQL: descartado para el MVP — aumenta
   falsos positivos en respuestas jurídicas.
3. Generar aliases automáticos con el modelo: descartado — riesgo de
   inferencia no autorizada.

## 6. Plan de carga propuesto (NO EJECUTAR)

1. Ejecutar el DDL de §3 (transacción, con verificación previa de que
   `land_use_compatibility` contiene solo los 546 registros de la Tabla 22).
2. Validar el JSON (`--cuadro-15`): 118 filas, 826 celdas, 283 permitido /
   543 prohibido, 10 notas, `needs_review=true` en todos los registros.
3. Cargar en transacción vía tabla de staging (mismo patrón de
   `apply_rows`), con `ON CONFLICT ... DO UPDATE` limitado a
   `documento_id='ppdu_cuauhtemoc' AND tabla_id='cuadro_15'`.
4. Verificación posterior: conteos por zonificación/estado y comparación
   muestra contra el PDF; cualquier discrepancia → rollback y auditoría.
5. Rollback: `DELETE FROM land_use_compatibility WHERE documento_id='ppdu_cuauhtemoc'`
   (los datos de la Tabla 22 no se tocan); la columna `nota_celda` puede
   quedarse (NULL en Tabla 22).

## 7. Riesgos

- El Cuadro 15 completo está marcado `needs_review=true`: los resultados
  llegarán al usuario con la limitación "pendiente de revisión" hasta que
  se complete la revisión humana.
- La procedencia del Cuadro 15 es pp. 64–88 del PDF; cualquier carga debe
  conservar `fuente_archivo` y `fuente_paginas` literales.
- Ninguna prueba técnica equivale a validación jurídica ni a verificación de
  vigencia normativa.
