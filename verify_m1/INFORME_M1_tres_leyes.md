# INFORME DE VERIFICACIÓN INTEGRAL M1 — TRES LEYES (solo lectura)

Fecha de verificación: los análisis se ejecutaron contra los archivos actuales de `leyes_cdmx/`.
Método: PDF como fuente primaria (pymupdf), comparación normalizada (minúsculas, sin puntuación/espacios) para textos, y cruce posicional encabezado↔chunk para metadatos. No se modificó ningún archivo del proyecto; los scripts quedaron en el scratchpad de sesión.

---

## 1. LEY DE ESTABLECIMIENTOS MERCANTILES PARA LA CDMX (5.4)

### Check 1 — SHA256, páginas, cobertura — **OK**
- SHA256: `93b451f31ba0bfbafc1c5e679271e79a46ef192ff15b9a3bc9219e2e5f3750e1` (539,140 bytes)
- PDF: **62 páginas** (esperadas 62) ✔
- `extracted.txt`: 62/62 marcadores `--- PAGE N ---`, sin faltantes, duplicados ni fuera de rango ✔
- `reviewed.txt`: 62/62 marcadores, sin faltantes ✔

### Check 2 — Encabezados de artículos 1..81 — **OK (con nota menor)**
Secuencia extraída del PDF: artículos 1–81 completos y en orden, más los bis: 8 Bis, 15 Bis, 27 Bis, 31 Bis, 42 Bis, 66 Bis, 71 Bis (los números sueltros 20/10/19/35/48/64/60Bis/76 que aparecen desordenados son referencias del cuerpo del texto y de los decretos de reforma, verificados como tales).
- extracted: secuencia 1..81 completa y ordenada ✔
- reviewed: idem ✔
- chunks: valores `articulo` cubren 1..81 (distribución en `verify_m1/chunks_report.json`) ✔
- Caso "Artícu lo 55": confirmado en extracted — literal `"Artícu lo 55. - En los Establecimientos Mercantiles"`. En reviewed quedó reparado: `"Artículo 55. - En los Establecimientos Mercantiles"`. En chunks: chunk `4bb15abe56f4` con `articulo='55'`, `cita_legal='..., Art. 55'`, contenido "En los Establecimientos Mercantiles denominados Baños Públicos, Masajes y Gimnasios..." — coincide con el PDF ✔

### Check 3 — Transitorios — **DISCREPANCIA (chunks)**
- PDF: la palabra "TRANSITORIOS" aparece en 12 páginas (47 = transitorios de la Ley, "Primero.- Esta Ley entrará en vigor a los treinta días hábiles..."; pp 49–62 = "TRANSITORIOS DEL DECRETO POR EL QUE SE REFORMAN...", etc.) ✔
- reviewed.txt: 21 menciones, incluida la principal: `"TRANSITORIOS Primero. - Esta Ley entrará en vigor..."` ✔
- extracted.txt: 20 menciones — el encabezado principal va partido: `"TRANSITOR IOS"` (página 47). Menor.
- **chunks: 0 chunks de transitorios.** La única coincidencia de "transitori" es incidental (chunk `1f3c7123aebb`, meta art. 81, texto sobre Recurso de Inconformidad). Todo el bloque pp 47–62 (transitorios de la Ley y de los 8 decretos de reforma) está ausente del JSON de chunks. **Discrepancia de cobertura.**

### Check 4 — Chunks — **OK (con observación)**
- 321 chunks; `cita_legal` presente en 321/321 ✔
- `needs_review=True` en 321/321 (100 %). Sin flags en false.

### Check 5 — Versión/vigencia (solo lo que declara el PDF, página 1) — **OK**
Literal del PDF: `"PUBLICADA EN LA GACETA OFICIAL DE LA CIUDAD DE MÉXICO EL 20 DE ENERO DE 2011"`, `"TEXTO VIGENTE"`, `"Última reforma publicada en la G.O. CDMX el 24 de diciembre de 2025"`.
- Metadato de chunks `fecha_ultima_reforma='2025-12-24'` (321/321) — consistente con la portada ✔
- `fecha_publicacion=None` en 321/321 — el metadato no reproduce la fecha de publicación declarada en portada (observación, no discrepancia de contenido).

---

## 2. LEY DE DESARROLLO URBANO DEL DF (5.1)

### Check 6 — SHA256, páginas, cobertura — **OK (reporte previo desactualizado)**
- SHA256: `6309bb77b873f350833c83e7061514918c6c63bae80a313b4be0005c67594321` (1,484,696 bytes)
- PDF: **69 páginas** (esperadas 69) ✔
- extracted: 69/69 marcadores ✔; reviewed: **69/69 marcadores** — el dato previo "reviewed=60, omite pp 61–69" **no corresponde al archivo actual** (`*_reviewed.txt` con fecha de modificación 29-nov).
- Contenido de pp 61–69 en reviewed, confirmado contra el PDF página por página (comparación normalizada): p61 firmas del decreto ("...veintisiete días del mes de abril..." + FELIPE LEAL FERNÁNDEZ.- FIRMA), pp 62–66 TRANSITORIOS del decreto de reforma publicado el 23/03/2017, p67 firmas ("Palacio Legislativo del Congreso... doce días del mes de agosto..."), pp 68–69 TRANSITORIOS del decreto que adiciona el art. 75 Bis. **Idénticas al PDF salvo 1 acento añadido en reviewed p61** ("FERNÁNDEZ" vs PDF "FERNANDEZ") — menor.
- **Transitorios en chunks: NO.** 0 chunks contienen transitorios; los 3 que mencionan "transitori*" son referencias del cuerpo (arts 35, 42 y 47, fracciones), y el único con "entrada en vigor" es del art. 92 (certificados). Todo el bloque pp 61–69 está ausente de `reviewed_chunks.json`. **Discrepancia de cobertura.**

### Check 7 — Arts. 18, 60 y 90 — **DISCREPANCIA (extracted y chunks)**
Texto real de los encabezados en el PDF (limpio): `"Artículo 18. La Comisión Mixta de Mobiliario Urbano es un órgano integrado por..."`, `"Artículo 60. Sólo mediante convenio en el que, según sea el caso..."`, `"Artículo 90. Las constancias, certificados, permisos, dictámenes, licencias..."`.
- extracted: encabezados partidos confirmados — literal `"Artículo 1 8. La Comisión Mixta..."` y `"Artículo 6 0. Sólo mediante convenio..."`; el 90 no fue detectado como encabezado por el mismo motivo: `"Artículo 9 0. Las constancias..."`.
- reviewed: 18 y 60 reparados ("Artículo 18", "Artículo 60"); **"Artículo 9 0" sigue partido en reviewed** (literal: `"Artículo 9 0. Las constancias, certificados, permisos, dictámenes..."`).
- chunks: el contenido de los tres artículos NO tiene chunk propio:
  - Art. 18 → dentro del chunk `d74b1b280a0e` con **`articulo='17'`**, `cita_legal='..., Art. 17'` (el chunk termina con "...a petición del Jefe de Gobierno y de la Secretaría.", final del art. 18).
  - Art. 60 → dentro del chunk `7f1faf1d2444` con **`articulo='59'`**, `cita_legal='..., Art. 59'`; el texto conserva dentro el encabezado partido: `"Artículo 6 0. Sólo mediante convenio..."`.
  - Art. 90 → dentro del chunk `cb2bfbaa50ce` con **`articulo='89'`**, `cita_legal='..., Art. 89'` (incluye "protocolización ante fedatario público", propio del art. 90).
  - El campo `articulo` de los chunks 18/60/90 no existe en toda la distribución (ausentes: 18, 60, 90).

### Check 8 — Secuencia de encabezados 1..110 (con bis 5, 24, 25, 33, 34, 42, 47, 67, 75, 94) — **OK en reviewed; alterados en extracted**
- PDF: 1..110 completo y en orden (más referencias finales 94Bis/3/7/37 en los transitorios, verificadas como tales).
- reviewed: 1..110 completo; únicamente el encabezado del **art. 90 alterado** ("Artículo 9 0").
- extracted: encabezados **faltantes/alterados: 18, 60 y 90** (partidos "1 8", "6 0", "9 0"). Ningún otro artículo afectado.

### Check 9 — Versión/vigencia (solo lo que declara el PDF, página 1) — **OK**
Literal: `"PUBLICADO EN LA GACETA OFICIAL DE LA CIUDAD DE MÉXICO EL 15 DE JULIO DE 2010"`, `"TEXTO VIGENTE"`, `"Última reforma publicada en la G.O. CDMX el 24 de octubre de 2025"`.
- Chunks: `fecha_ultima_reforma='2025-10-24'` (397/397) consistente ✔; `fecha_publicacion=None`.

---

## 3. LEY DE CULTURA CÍVICA DE LA CIUDAD DE MÉXICO (2.9)

### Check 10 — SHA256, páginas, cobertura — **OK**
- SHA256: `f67b7b592b53eacfaa99b5b49646aa054f784ee67029ce94a9673f846b229a87` (510,070 bytes)
- PDF: **59 páginas** (esperadas 59) ✔
- extracted: 59/59 marcadores ✔; reviewed: 59/59 ✔

### Check 11 — Secuencia de artículos y "huecos" — **DISCREPANCIA conceptual (la lista previa de huecos era falsa)**
- El PDF contiene **1..142 completos + 28 BIS, sin huecos reales**. Los supuestos huecos 29, 30, 34, 47 y 73 de la revisión previa **existen en el PDF (TEXTO VIGENTE)** con encabezados malformados que rompían la extracción:
  - `"Artículo. 29.- Son infracciones contra el entorno urbano de la Ciudad:"` (tras la nota "Artículo y Fracciones adicionados G.O. CDMX 27/08/25")
  - `"Articulo. 30.- Las sanciones aplicables a las infracciones cívicas son: I. Amonestación..."`
  - `"Artículo. 34.- Las sanciones por infracciones en materia de tránsito..."`
  - `"Artículo.47.- Las personas probables infractores tienen derecho a:"`
  - `"Artículo73.- Cuando comparezca la Persona Probable Infractora..."`
- reviewed: el 29 fue normalizado ("Artículo 29. -"), pero **30, 34, 47 y 73 conservan el formato malformado** ("Articulo. 30. -", "Artículo. 34. -", "Artículo.47. -", "Artículo73. -").
- Arts. 29, 31 y 32 vs PDF (comparación normalizada):
  - Art. 29: reviewed idéntico al PDF (única diferencia: el marcador `--- PAGE 19 ---` embebido). En chunks está dentro del chunk `b1b195f62a0c` (meta **'28'**), no tiene chunk/meta propio.
  - Art. 31: reviewed idéntico al PDF (1,065 caracteres normalizados, coincidencia exacta). Chunk propio `3acc2860f7f0`, `articulo='31'`, `cita_legal='..., Art. 31'`, contiene todo el artículo incluida la nota "Párrafo adicionado G.O. CDMX 27/08/25" ✔
  - Art. 32: ver check 12.

### Check 12 — Tabla del artículo 32 — **OK en contenido; representación degradada; sin archivo estructurado**
- Ubicación en el PDF: **páginas 20 y 21**. Encabezado de columnas: `Artículo | Fracción | Clase`. Filas reconstruidas con coordenadas:
  - Art. 26: I→A; II, V, IX y X→B; III, IV, VI, VII y VIII→D; XI→E
  - Art. 27: II→A; III, V y VI→B; I, IV y VII→D
  - Art. 28: I, III y IV→B; (continuación en p. 21) V, V BIS, VI, VII, VIII, X, XII, XIII, XIV y XIX→D; II, XI, XV, XVI, XVII y IX→**sin letra de clase visible en el PDF** (la "D" de la fila está alineada con el grupo anterior)
  - Art. 28 BIS: I, II, III y IV→F
  - Art. 29: I, II, III, IV, V y VII→B; VI, VIII y XV→D; IX, X, XI, XII, XIII y XIV→C
  - Nota al pie de la tabla: "Artículo reformado G.O. CDMX 27/08/25"
- Representación en reviewed.txt (pp 20–21): **texto corrido**, no tabla; conserva todos los tokens (encabezados de columna, los 5 artículos, los 12 grupos de fracciones y las letras A/B/C/D/E/F). **Ninguna fila se perdió.**
- Representación en chunks: 1 chunk, `53a375f01978`, **`articulo='32'`, `cita_legal='..., Art. 32'`** (correcto), con el cuadro completo como texto corrido. Verificados por anclas: "V BIS, VI, VII", "II, XI, XV", "I, II, III y IV", "IX, X, XI, XII, XIII y XIV" — todos presentes solo en ese chunk.
- Archivo estructurado: **no existe**. `leyes_cdmx/tablas_estructuradas/` contiene únicamente archivos `PPCU_Hipodromo_*` (22 tablas + manifiesto + informe de validación); no hay ningún archivo de la tabla del art. 32 de la Ley de Cultura Cívica.

### Check 13 — Chunks con artículo mal asignado — **DISCREPANCIA**
Cruce de los 452 chunks contra la posición real de su texto en reviewed.txt (con desambiguación por orden de documento y texto repetido marcado como ambiguo):
- **13 chunks de contenido del art. 47 (lista de derechos de la persona probable infractora, fracciones I–XIII) llevan `articulo='46'`** con `cita_legal` "Art. 46, Fracc. I...XIII": `bfac259f5e57`, `0af6543597b3`, `be300d060b12`, `894496dd47cc`, `31eaf759f7b9`, `4b56629a8b7e`, `853d65a71e54`, `dfd2ed6c8404`, `aaeea3ce7917`, `ea01968d2143`, `aba9a34011d8`, `2af5c6f79164`, `14fec95afd65`. El PDF es claro: `"Artículo.47.- Las personas probables infractores tienen derecho a: I. Que se le informe..."` (el art. 46 real dice: "En el supuesto de que la persona infractora no realice el trabajo en favor de la comunidad, la Persona Juzgadora emitirá la orden de presentación...").
- **El contenido real del art. 46 está ausente de los chunks** (0 coincidencias para "no realice el trabajo en favor", "orden de presentación a efecto", "correcciones disciplinarias").
- Artículos completos absorbidos en chunks con metadato del artículo anterior (el metadato/cita no los menciona): 28 BIS + 29 + 30 dentro del chunk meta '28' (`b1b195f62a0c`); 34 dentro del chunk meta '33' (`ce317892d227`); 73 dentro del chunk meta '72' (`126e2902f2c7`).
- Sin distinción "BIS" en el metadato `articulo` en las tres leyes: en 5.4 hay 10 chunks con encabezados "Artículo N Bis" dentro del texto (p.ej. `4471078da249` meta '8' contiene "Artículo 8 Bis"); en 5.1, 5 chunks (p.ej. `8c80e24ae356` meta '5' contiene "Artículo 5 Bis"); en 2.9, 28 BIS dentro de `b1b195f62a0c` (meta '28').
- 5.4 y 5.1: **0 mismatches** por inicio de chunk (los 30 chunks "cortos" no localizables textualmente —"Se deroga.", "Las demás que...", etc.— fueron resueltos por posición entre vecinos y todos resultaron consistentes con su metadato).
- Caso ambiguo resuelto como correcto: chunk `e0deefb82e6d` (meta 63, Fracc. I) — la frase "Multa por el equivalente de 1 a 10 veces la Unidad de Medida..." aparece legítimamente en los arts. 62 (fracc. II) y 63 (fracc. I) del PDF; la cita del chunk corresponde al art. 63 ✔.

### Check 14 — Reforma declarada (solo lo literal del PDF, página 1) — **DISCREPANCIA en metadato**
Literal: `"PUBLICADA EN LA GACETA OFICIAL DE LA CIUDAD DE MÉXICO EL 07 DE JUNIO DE 2019"`, `"TEXTO VIGENTE"`, `"Última reforma publicada en la G.O. CDMX el 10 de abril de 2026."`
- Chunks: `fecha_ultima_reforma='2026-04-10'` (452/452) consistente ✔
- **`fecha_publicacion='2017-12-29'` en los 452 chunks — NO coincide con la fecha de publicación declarada en la portada del PDF (07/06/2019).** Origen no verificado en el propio PDF ("no localizado" en la fuente).

---

## TABLA DE DISCREPANCIAS

| # | Archivo | Elemento | Página fuente | Texto fuente (PDF) vs derivado | Severidad |
|---|---------|----------|---------------|-------------------------------|-----------|
| 1 | 5.4 reviewed_chunks.json | Transitorios (Ley + 8 decretos) | PDF pp 47–62 | PDF/reviewed: "TRANSITORIOS Primero.- Esta Ley entrará en vigor..." → chunks: 0 chunks | **Alta** |
| 2 | 5.1 reviewed_chunks.json | Transitorios y firmas de decretos de reforma | PDF pp 61–69 | PDF/reviewed: "TRANSITORIOS DEL DECRETO...", firmas → chunks: 0 chunks | **Alta** |
| 3 | 2.9 reviewed_chunks.json | 13 chunks del art. 47 asignados al art. 46 | PDF p. 23 aprox. ("Artículo.47.- Las personas probables infractores tienen derecho a:") | meta/cita "Art. 46, Fracc. I–XIII" vs contenido real del art. 47 | **Alta** |
| 4 | 2.9 reviewed_chunks.json | Contenido del art. 46 ausente | PDF ("...la Persona Juzgadora emitirá la orden de presentación...") | 0 chunks con ese contenido | **Alta** |
| 5 | 5.1 reviewed_chunks.json | Arts. 18, 60, 90 sin chunk/meta propio | PDF arts. 18, 60, 90 | Fusionados en chunks meta '17', '59' y '89' (`d74b1b280a0e`, `7f1faf1d2444`, `cb2bfbaa50ce`) | **Alta** |
| 6 | 2.9 chunks (metadato) | fecha_publicacion='2017-12-29' (452/452) | PDF p. 1: "PUBLICADA... EL 07 DE JUNIO DE 2019" | Metadato ≠ portada; 07/06/2019 "no localizado" en metadato | **Media** |
| 7 | 5.1 reviewed.txt | Encabezado art. 90 sin reparar | PDF: "Artículo 90." | reviewed: "Artículo 9 0." (partido) | Media |
| 8 | 2.9 reviewed.txt | Encabezados malformados sin normalizar | PDF: "Articulo. 30.-", "Artículo. 34.-", "Artículo.47.-", "Artículo73.-" | reviewed los conserva igual (solo el 29 fue normalizado) | Media |
| 9 | 2.9 chunks | Art. 29 y 30 absorbidos en chunk meta '28'; art. 34 en meta '33'; art. 73 en meta '72' | PDF arts. 29/30/34/73 | El metadato/cita no menciona los artículos absorbidos | Media |
| 10 | 3 leyes, chunks | Artículos BIS sin distinción en `articulo` | PDF: "Artículo 8 Bis", "5 Bis", "28 BIS", etc. | meta solo número base (10 chunks en 5.4, 5 en 5.1, 28 BIS en 2.9) | Media |
| 11 | 5.4 extracted.txt | Encabezado principal de transitorios partido | PDF p. 47: "TRANSITORIOS" | extracted: "TRANSITOR IOS" | Baja |
| 12 | 5.1 extracted.txt | Encabezados de arts. 18 y 60 partidos | PDF: "Artículo 18.", "Artículo 60." | extracted: "Artículo 1 8.", "Artículo 6 0." (reparados en reviewed) | Baja |
| 13 | 5.1 reviewed.txt | Acento añadido en nombre propio | PDF p. 61: "FELIPE LEAL FERNANDEZ" | reviewed: "FELIPE LEAL FERNÁNDEZ" | Baja |
| 14 | 3 leyes, chunks | needs_review=True en 100 % (321/321, 397/397, 452/452) | — | Flag nunca se desactiva tras la revisión | Baja (observación) |
| 15 | Reporte previo M1 | Cobertura reviewed 5.1 "60 pp, omite 61–69" | — | El archivo actual (29-nov) tiene 69/69 con transitorios y firmas | Nota (desactualizado) |

## RESUMEN DE CHECKS

| Check | Ley | Resultado |
|-------|-----|-----------|
| 1 | 5.4 SHA256/páginas/cobertura | OK |
| 2 | 5.4 encabezados 1..81 + caso art. 55 | OK |
| 3 | 5.4 transitorios PDF/reviewed/chunks | DISCREPANCIA (chunks) |
| 4 | 5.4 chunks/cita_legal/needs_review | OK (needs_review 100 % True) |
| 5 | 5.4 versión/vigencia | OK (portada: 20-ene-2011; última reforma 24-dic-2025) |
| 6 | 5.1 SHA256/páginas/cobertura/transitorios en chunks | Cobertura OK (69/69, reporte previo desactualizado); transitorios ausentes en chunks → DISCREPANCIA |
| 7 | 5.1 arts. 18/60/90 | DISCREPANCIA (partidos en extracted; "9 0" sigue en reviewed; contenido fusionado en chunks 17/59/89) |
| 8 | 5.1 secuencia 1..110 | OK en reviewed (solo art. 90 alterado); extracted altera 18/60/90 |
| 9 | 5.1 versión/vigencia | OK (portada: 15-jul-2010; última reforma 24-oct-2025) |
| 10 | 2.9 SHA256/páginas/cobertura | OK |
| 11 | 2.9 secuencia/huecos/arts 29-31-32 | DISCREPANCIA conceptual: los 5 "huecos" existen en el PDF (encabezados malformados); arts. 29/31/32 íntegros en reviewed; art. 31 con chunk propio OK |
| 12 | 2.9 tabla art. 32 | OK en contenido (pp 20–21, 12 grupos fracción-clase, sin filas perdidas); degradada a texto corrido en reviewed/chunk; sin archivo estructurado |
| 13 | 2.9 chunks mal asignados | DISCREPANCIA (13 chunks 47→46; art. 46 ausente; artículos absorbidos) |
| 14 | 2.9 reforma | OK en portada (07-jun-2019; última reforma 10-abr-2026); fecha_publicacion del chunk (2017-12-29) no coincide → DISCREPANCIA |

## ARCHIVOS VERIFICADOS (todos en `leyes_cdmx/`, solo lectura)

- LEY_DE_ESTABLECIMIENTOS_MERCANTILES_PARA_LA_CDMX_5.4.pdf / _extracted.txt / _reviewed.txt / _reviewed_chunks.json
- LEY_DE_DESARROLLO_URBANO_DEL_DF_5.1.pdf / _extracted.txt / _reviewed.txt / _reviewed_chunks.json
- LEY_DE_CULTURA_CIVICA_DE_LA_CIUDAD_DE_MEXICO_2.9.pdf / _extracted.txt / _reviewed.txt / _reviewed_chunks.json
- leyes_cdmx/tablas_estructuradas/ (inventario: solo PPCU_Hipodromo_*, sin tabla del art. 32 de 2.9)

NO VERIFICABLE: ninguna de las tres leyes declara en el PDF datos de vigencia distintos de los transcritos; no se declaró vigencia alguna sin fuente. El origen del valor `fecha_publicacion='2017-12-29'` de los chunks de 2.9 no consta en el PDF (no localizado en la fuente).
