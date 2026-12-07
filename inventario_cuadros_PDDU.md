# Inventario de cuadros, tablas y elementos gráficos — PDDU Cuauhtémoc

**Fecha:** 2026-11-12 (trabajo J-19, Semana 10).
**Fuente definitiva:** `leyes_cdmx/PDDU-CUAUHTÉMOC.pdf` (316 páginas).
**Referencia metodológica:** `inventario_tablas_PPCU.md` y `auditoria_PPCU_tabla_22.md` (PPCU-Hipódromo).

## Alcance y decisiones de alcance

- **No se corrige ni reconstruye** `PDDU-CUAUHTÉMOC_extracted.txt`: las diferencias de formato y orden del texto regenerado no impiden la recuperación tabular, que se hace directamente contra el PDF.
- **No se modifica** `PDDU-CUAUHTÉMOC_reviewed.txt`; se usa como apoyo de localización y contraste.
- El PDF es la fuente definitiva para resolver discrepancias. Un contenido no presente en `extracted.txt` no se declara ajeno al documento por ese solo hecho.
- Se conserva la estructura particular de cada tabla; no se fuerza un esquema único.
- Los mapas (sección VIII, Información Gráfica) se documentan como existentes, sin trabajo GIS/OCR.

## Archivos auditados

| Archivo | SHA256 | Tamaño | Tipo | Observación |
|---|---|---:|---|---|
| `leyes_cdmx/PDDU-CUAUHTÉMOC.pdf` | `ab2966c6bdab395075a77601d1a81034ecbcd53afe22c1fcc32978af6f03cc66` | — | PDF original | Fuente definitiva; 316 páginas. |
| `leyes_cdmx/PDDU-CUAUHTÉMOC_reviewed.txt` | — | — | texto revisado | Apoyo de localización; sin modificaciones. |
| `leyes_cdmx/PDDU-CUAUHTÉMOC_extracted.txt` | — | — | texto extraído | Descartado como fuente por decisión de alcance; sin modificaciones. |

## Inventario principal

| Número | Título literal | Página(s) | Tipo de contenido | Filas × columnas | Relevancia para el MVP | Método de recuperación | Estado de recuperación |
|---|---|---|---|---|---|---|---|
| Cuadro 1 | `Crecimiento y densidad de Población en la Delegación Cuauhtémoc` | 18 | Estadístico / diagnóstico | no determinado | Baja (contexto demográfico) | Parser de rejilla fina (hrules/vrules) | Pendiente |
| Cuadro 2 | `Tasa de Crecimiento` | 19 | Estadístico | no determinado | Baja | Parser de rejilla fina | Pendiente |
| Cuadro 3 | `Nivel Educativo de la población en la Delegación para el año 2000` | 19 | Estadístico | no determinado | Baja | Parser de rejilla fina | Pendiente |
| Cuadro 4 | `Distribución de la Población en Edad de Trabajar` | 20 | Estadístico | no determinado | Baja | Parser de rejilla fina | Pendiente |
| Cuadro 5 | `Ocupación de la PEA en la Delegación Cuauhtémoc, 2000` | 21 | Estadístico | no determinado | Baja | Parser de rejilla fina | Pendiente |
| Cuadro 6 | `Distribución de la Población Económicamente Activa por sector de actividad` | 22 | Estadístico | no determinado | Baja | Parser de rejilla fina | Pendiente |
| Cuadro 7 | `Población Ocupada por Grupos de Ingreso` | 22 | Estadístico | no determinado | Baja | Parser de rejilla fina | Pendiente |
| Cuadro 8 | `Población Subempleada y Tasa de Subempleo` | 23 | Estadístico | no determinado | Baja | Parser de rejilla fina | Pendiente |
| Cuadro 9 | `Unidades Económicas 1988 –1999` | 24 | Estadístico / económico | no determinado | Baja | Parser de rejilla fina | Pendiente |
| Cuadro 10 | `Personal Ocupado en Unidades Económicas 1988-1999` | 24 | Estadístico / económico | no determinado | Baja | Parser de rejilla fina | Pendiente |
| Cuadro 11 | `Condición Patrimonial de los Inmuebles en la Delegación Cuauhtémoc` | 36 | Estadístico / patrimonio | no determinado | Media-baja (contexto patrimonial) | Parser de rejilla fina | Pendiente |
| Cuadro 12 | `Distribución de los Inmuebles con atributos Patrimoniales por Colonia` | 36 | Estadístico / patrimonio | no determinado | Media-baja | Parser de rejilla fina | Pendiente |
| Cuadro 13 | `Diagnóstico de Riesgo y Vulnerabilidad en la Delegación Cuauhtémoc` | 41 | Diagnóstico / riesgo | no determinado | Media-baja | Parser de rejilla fina | Pendiente |
| Cuadro 14 | `Proyección de Población, 2003-2025. Escenario Programático` | 43 | Estadístico / proyección | no determinado | Baja | Parser de rejilla fina | Pendiente |
| **Cuadro 15** | `Tabla de Usos del Suelo en Suelo Urbano` | 64–74 | **Normativo / compatibilidad de usos** | 118 filas × 7 zonas (H, HO, HC, HM, CB, E, EA) | **Alta (núcleo normativo del PDDU)** | Parser de rejilla + validación visual celda por celda | **Recuperado y validado** → `PDDU-CUAUHTÉMOC_cuadro_15.json` |
| — | Tabla de inmuebles con uso autorizado (Norma de Ordenación Particular para Predios con Normatividad Específica) | 89–93 | **Normativa / predios específicos** | 63 filas × 3 columnas (No., Ubicación, Uso Autorizado) | **Alta (normatividad específica por predio)** | Reglas horizontales (PyMuPDF) | **Recuperado y validado** → `PDDU-CUAUHTÉMOC_inmuebles_uso_autorizado.json` |
| **Cuadro 16** | `Normas de Ordenación sobre Vialidad` | 93–94 | **Normativo / vialidad** | 5 filas × 4 columnas | **Alta (normas por vialidad/tramo)** | Reglas horizontales (PyMuPDF) | **Recuperado y validado** → `PDDU-CUAUHTÉMOC_cuadro_16.json` |
| **Cuadro 17** | `Plazos de ejecución de acciones` | 97–107 | Programático / plazos | Parte A: 3 filas × 3 columnas; Parte B: 64 bandas de fila en 9 páginas (con filas de continuación por celdas fusionadas); p. 105: lista de 35 acciones | Media (contexto programático, no norma de uso de suelo) | Rejilla fina: filas = bandas entre reglas horizontales, columnas por reglas verticales | **Recuperado, con notas de revisión** → `PDDU-CUAUHTÉMOC_cuadro_17.json` |
| Gráfico 1 | `Nivel educativo de la población en la Delegación al año 2000` | 20 | Gráfica | — | Baja | No tabular; no recuperar | Documentado |
| Gráfico 2 | `Distribución de la Población en Edad de Trabajar en el año 2000` | 21 | Gráfica | — | Baja | No tabular; no recuperar | Documentado |
| Gráfico 3 | `Distribución de la Población Económicamente Activa por sector en el año 2000` | 22 | Gráfica | — | Baja | No tabular; no recuperar | Documentado |
| Gráfico 4 | `Población ocupada por grupos de ingreso en el año 2000` | 23 | Gráfica | — | Baja | No tabular; no recuperar | Documentado |
| Gráfico 5 | `Índice de Marginación` | 25 | Gráfica | — | Baja | No tabular; no recuperar | Documentado |
| Gráfico 6 | `Dosificación de Usos del Suelo` | 63 | Gráfica / figura normativa | — | Por determinar (posible apoyo visual de la dosificación del Cuadro 15) | Inspección visual; no OCR | Documentado |
| — | Sección VIII. Información Gráfica (mapas) | 112–123 | Mapas / planos | — | Alta como referencia, no recuperable como texto | No intentar OCR/GIS en esta fase | Documentado (sin texto extraíble) |
| — | Anexo. Patrimonio Cultural Urbano | 124–315 | Catálogo de inmuebles patrimoniales | ≈9,000 registros (No., Calle, No. Oficial, Cuenta Catastral, INAH, INBA, SEDUVI) | Baja para el MVP actual | Parser de reglas horizontales (mismo método de inmuebles); volumen grande | Pendiente (fuera del alcance de esta fase) |

## Observaciones relevantes de inventario

### 1) Clasificación funcional

- **Tablas normativas de uso de suelo:** Cuadro 15, tabla de inmuebles con uso autorizado, Cuadro 16.
- **Cuadro programático:** Cuadro 17 (plazos y programas de acción; no es norma de compatibilidad).
- **Cuadros estadísticos / diagnóstico:** Cuadros 1–14.
- **Catálogo:** Anexo de Patrimonio Cultural Urbano.
- **Gráficas y mapas:** Gráficos 1–6 y sección VIII.

### 2) Separación de funciones jurídicas

Las cuatro tablas normativas se mantienen en archivos y esquemas separados:

- Cuadro 15: matriz actividad × zonificación con estados literales (`permitido`, `prohibido`, condicionados).
- Inmuebles pp. 89–93: usos autorizados para predios con normatividad específica (no es una matriz de compatibilidad).
- Cuadro 16: normas de ordenación por vialidad y tramo (encabezado literal de la cuarta columna: "Usos Permitido", sic).
- Cuadro 17: plazos de ejecución de acciones programáticas.

No deben mezclarse en una sola estructura ni integrarse a una misma tabla de consulta sin diseño previo.

### 3) Páginas con contenido tabular no tabulado

- pp. 75–88: notas y usos prohibidos complementarios al Cuadro 15 (texto normativo corrido, no tabular). Su recuperación es de texto, no tabular.
- p. 105: lista de acciones bajo "Conservación patrimonial y paisaje urbano", parcialmente duplicada en p. 106; documentada como lista literal en `parte_c_lista_p105` del JSON del Cuadro 17.

## Archivos generados (esta fase)

| Archivo | Contenido | Estado |
|---|---|---|
| `leyes_cdmx/PDDU-CUAUHTÉMOC_cuadro_15.json` | 118 filas, 826 celdas, 0 celdas `por validar`, `needs_review: true` | Validado visualmente celda por celda (pp. 64–74) |
| `leyes_cdmx/PDDU-CUAUHTÉMOC_inmuebles_uso_autorizado.json` | 63 filas, numeración 1..63 completa | Validación literal aprobada |
| `leyes_cdmx/PDDU-CUAUHTÉMOC_cuadro_16.json` | 5 filas, numeración 1..5 completa | Validación literal aprobada |
| `leyes_cdmx/PDDU-CUAUHTÉMOC_cuadro_17.json` | Parte A (3), Parte B (64 bandas), narrativas por página, lista p. 105 | Validación literal aprobada; filas de continuación marcadas para revisión |
| `tests/pddu_cuadros_texto_parser.py` | Parser regenerable de las tres tablas de texto | Ejecutable con `.venv/bin/python tests/pddu_cuadros_texto_parser.py` |
| `tests/validacion_cuadros_texto.py` | Validación literal contra el PDF (cobertura de tokens por página) | Ejecutable con `.venv/bin/python tests/validacion_cuadros_texto.py` |
| `auditoria_PDDU_cuadros.md` | Informe de validación contra el PDF | Ver informe de validación |
