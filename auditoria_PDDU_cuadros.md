# Auditoría documental y comparativa — Cuadros del PDDU Cuauhtémoc

## Resumen ejecutivo

Se recuperaron y validaron contra el PDF cuatro tablas del PDDU-Cuauhtémoc:
el **Cuadro 15** (Tabla de Usos del Suelo en Suelo Urbano, pp. 64–74), la
**tabla de inmuebles con uso autorizado** (pp. 89–93), el **Cuadro 16**
(Normas de Ordenación sobre Vialidad, pp. 93–94) y el **Cuadro 17** (Plazos
de ejecución de acciones, pp. 97–107). La validación literal cubre 6,213
tokens contra sus páginas de fuente sin discrepancias. El Cuadro 15 fue
además validado visualmente celda por celda. El Cuadro 17 conserva filas de
continuación por celdas fusionadas marcadas con nota para revisión humana.
No se infirió ningún valor de celda; no se mezclaron tablas con funciones
jurídicas distintas.

## Archivos auditados

| Archivo | Rol | Observación |
|---|---|---|
| `leyes_cdmx/PDDU-CUAUHTÉMOC.pdf` | Fuente definitiva | SHA256 `ab2966c6…03cc66`; 316 páginas. |
| `leyes_cdmx/PDDU-CUAUHTÉMOC_reviewed.txt` | Apoyo de localización | Sin modificaciones. |
| `leyes_cdmx/PDDU-CUAUHTÉMOC_extracted.txt` | Descartado por decisión de alcance | Sin modificaciones. |

Archivos generados (todos regenerables con `tests/pddu_cuadros_texto_parser.py`):

| Archivo | Contenido |
|---|---|
| `leyes_cdmx/PDDU-CUAUHTÉMOC_cuadro_15.json` | 118 filas, 826 celdas (543 `prohibido`, 283 `permitido`, 0 `por validar`), `needs_review: true`. |
| `leyes_cdmx/PDDU-CUAUHTÉMOC_inmuebles_uso_autorizado.json` | 63 filas, numeración 1..63 completa. |
| `leyes_cdmx/PDDU-CUAUHTÉMOC_cuadro_16.json` | 5 filas, numeración 1..5 completa. |
| `leyes_cdmx/PDDU-CUAUHTÉMOC_cuadro_17.json` | Parte A (3 filas), Parte B (64 bandas), narrativas por página, lista p. 105 (35 acciones). |

## Método

- **Parser:** `tests/pddu_cuadros_texto_parser.py` (PyMuPDF). Adaptación del
  procedimiento de la Tabla 22 del PPCU: reglas del PDF, texto literal,
  procedencia por página, marcas de revisión.
- **Inmuebles y Cuadro 16:** bandas de fila por reglas horizontales
  (`hrules`, min_width=200) y columnas por rangos de x verificados contra
  el PDF (inmuebles: No. <77.5, Ubicación 77.5–305, Uso Autorizado
  305–560; Cuadro 16: No. 50–84, Vialidad 84–177, Tramo 177–325.5, Usos
  Permitido 325.5–560).
- **Cuadro 17 Parte A (p. 97):** bandas por coordenadas fijas
  (Corto/3/2011, Mediano/6/2014, Largo/9/2017).
- **Cuadro 17 Parte B (pp. 98–107):** hallazgo clave de esta fase: con
  umbrales finos (`vrules(min_height=8)`, `hrules(min_width=100)`) el PDF
  **sí trae rejilla completa** en 9 de las 10 páginas. Filas = bandas entre
  reglas horizontales consecutivas; cada span se asigna por su centro
  vertical; columnas por las 5 reglas verticales reales de cada página.
  El encabezado repetido se descarta; las bandas narrativas entre tablas
  (p. ej. p. 102 tiene dos tablas separadas por texto) se detectan por
  spans de ancho completo y se conservan literalmente en
  `parte_b_listas_narrativas`.
- **p. 105:** sin rejilla ni reglas; se documenta como lista literal de 35
  acciones bajo "Conservación patrimonial y paisaje urbano"
  (`parte_c_lista_p105`), separada de la parte B.
- **Cuadro 15:** recuperación y validación visual celda por celda
  documentadas previamente (overlays pp. 64–74, todas coinciden).

## Resultados de validación

### 1) Validación literal contra el PDF (`tests/validacion_cuadros_texto.py`)

Comprueba numeración completa, páginas de fuente dentro del rango
declarado y que **todo token de cada celda aparezca en el texto de su
página de fuente** (detecta palabras inventadas o páginas mal asignadas;
no valida orden de lectura ni fronteras de fila, que se cubren con
revisión visual y marcas de revisión).

| Tabla | Filas | Celdas | Tokens | Resultado |
|---|---:|---:|---:|---|
| inmuebles (pp. 89–93) | 63 | 126 | 1,930 | Aprobada; numeración 1..63 completa |
| cuadro_16 (pp. 93–94) | 5 | 15 | 229 | Aprobada; numeración 1..5 completa |
| cuadro_17 parte A (p. 97) | 3 | 9 | 9 | Aprobada |
| cuadro_17 parte B (pp. 98–107) | 64 | 209 | 1,721 | Aprobada; ver pendiente 1 |
| cuadro_17 narrativas | 9 págs. | 151 | 1,861 | Aprobada |
| cuadro_17 lista p. 105 | 35 acciones | — | 414 | Aprobada |
| **Total** | — | — | **6,213** | **Sin tokens ajenos a su página** |

### 2) Validación visual de muestras (overlays)

- **p. 98** (`tests/evidencia_pddu/p98_overlay.png`): las 5 reglas
  verticales coinciden con los bordes de columna; las bandas de fila
  delimitan las 5 filas visibles (Marginalidad; Desarrollo Económico con
  2 subprogramas; Comercio informal; Comercio y Servicios).
- **p. 104** (`tests/evidencia_pddu/p104_original.png`,
  `p104_overlay.png`): la tabla al pie (y≈483–733) tiene rejilla; las
  bandas y columnas del parser coinciden con los bordes dibujados. La
  celda fusionada "Aplicación de la legislación en materia de Protección
  Civil" queda dividida entre sus bandas, con texto literal en cada
  fragmento.
- **Cuadro 15 (pp. 64–74):** validación visual completa celda por celda,
  11/11 páginas coinciden (documentada previamente).

### 3) Verificaciones de estructura

- Inmuebles: 63 filas, `no` 1..63 continuo, páginas 89–93.
- Cuadro 16: 5 filas, `no` 1..5, páginas 93–94; encabezado literal
  "Usos Permitido" conservado (sic).
- Cuadro 17 parte A: Corto/3/2011, Mediano/6/2014, Largo/9/2017.
- Cuadro 17 parte B: 64 bandas en páginas 98–104, 106, 107; 12 con nota
  de posible celda fusionada; p. 105 separada.
- Cuadro 15: 118 filas, 826 celdas, sin celdas `por validar`, notas 1 y 2
  conservadas.

## Hallazgos clave

### Confirmado

- Las cuatro tablas normativas/programáticas del PDDU están recuperadas
  con procedencia por página y texto literal.
- La rejilla de la parte B del Cuadro 17 es recuperable con umbrales
  finos; no se requirió segmentación heurística por espacios.
- El Cuadro 15 coincide visualmente celda por celda con el PDF en las 11
  páginas revisadas.

### Pendiente de revisión humana

1. **Cuadro 17 parte B (principal pendiente):** las celdas fusionadas
   (Programa o Ubicación que abarcan varias filas) quedan divididas por
   bandas: el texto literal aparece en la banda de su centro vertical y
   las filas de continuación tienen celdas vacías con `nota`. Reconstruir
   la celda completa requiere decisión de revisión (62 bandas en 9
   páginas; 12 con nota de fusión).
2. **Filas que continúan entre páginas** en la parte B (p. ej. fin de
   p. 98 → inicio de p. 99): aparecen como bandas separadas por página.
3. **Cuadro 16, fila 3:** el tramo "A´ Aplica a los predios con frente
   oficial a la Glorieta de los Insurgentes" traspasa columnas en el
   original; el texto se conserva literal en la celda Tramo.
4. **p. 105:** lista parcialmente duplicada en p. 106; la duplicación se
   conserva sin resolver (decisión editorial pendiente).
5. **Inmuebles, filas 1–9 (p. 89):** la columna Ubicación contiene
   descripciones que inician con clave de zonificación (p. ej. "HM 4/20/M
   en el Barrio de la Romita…"); es la literalidad del PDF, pero conviene
   revisión editorial antes de indexar.
6. **Cuadros 1–14 y Anexo (pp. 124–315):** no recuperados en esta fase
   (ver `inventario_cuadros_PDDU.md`).

### No recuperable como texto

- Mapas de la sección VIII (pp. 112–123): sin texto extraíble; solo
  documentados.
- Gráficos 1–6: elementos gráficos; documentados, no tabulados.

## Recomendación de integración al recuperador

1. **No integrar aún.** Los JSON de esta fase son artefactos de
   recuperación; la integración al recuperador (`retriever.py`) es la
   tarea J-22 y requiere decisión de esquema.
2. **Esquema propuesto cuando se integre:** cargarlos como colecciones
   separadas en `land_use_compatibility`-style: una tabla por función
   jurídica (cuadro_15 → matriz de compatibilidad; inmuebles → búsqueda
   por dirección/predio; cuadro_16 → filtros por vialidad/tramo;
   cuadro_17 → metadato programático, no para responder compatibilidad).
3. **Chunking:** cada fila como chunk independiente con `cita_legal`
   (documento, cuadro, página), reutilizando
   `legal_document_processor.py`; no duplicar el chunking.
4. **Marcas de revisión:** propagar `needs_review` y las `nota` al esquema
   de carga; filtrar en retrieval solo tras cierre de revisión humana.
5. **El Cuadro 15 es el único listo** para consulta de compatibilidad sin
   pasos adicionales; inmuebles y Cuadro 16 pueden integrarse tras la
   revisión de los pendientes 3 y 5; el Cuadro 17 debe esperar revisión
   de fusiones (pendiente 1).

## Criterio de aceptación del presente informe

- Toda celda recuperada es literal del PDF y tiene página de fuente.
- Ninguna celda fue inferida; las dudosas quedaron marcadas, no
  eliminadas.
- Las tablas con funciones jurídicas distintas permanecen en archivos
  separados.
- La validación es reproducible: `tests/pddu_cuadros_texto_parser.py` y
  `tests/validacion_cuadros_texto.py` con `.venv/bin/python`.
- El alcance de la evidencia queda documentado: la validación literal es
  por token; la visual, completa para el Cuadro 15 y de muestra (p. 98,
  p. 104) para la parte B del Cuadro 17.
