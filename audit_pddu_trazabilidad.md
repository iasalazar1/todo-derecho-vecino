# M1 — Trazabilidad Documental: PDDU-Cuauhtémoc

## 3. Cobertura PDF → TXT extraído → TXT revisado → JSON de chunks

### 3.1 Datos base

| Elemento | Valor |
|---|---|
| PDF fuente (`PDDU-CUAUHTÉMOC.pdf`) | 316 páginas, 5,922,057 bytes, ago 3 16:21 |
| TXT extraído (`PDDU-CUAUHTÉMOC_extracted.txt`) | 18,604 líneas, 316 marcadores PAGE, oct 3 16:21 |
| TXT revisado (`PDDU-CUAUHTÉMOC_reviewed.txt`) | 39 líneas (flujo continuo), 314 marcadores PAGE, sep 24 19:11 |
| JSON de chunks (`PDDU-CUAUHTÉMOC_reviewed_chunks.json`) | 13 chunks, oct 3 12:22 |

### 3.2 Cobertura de páginas

| Página PDF | Marcador en extracted.txt | Presencia en reviewed.txt | Presencia en JSON/chunk | Comentario |
|---|---|---|---|---|
| Página 1 (portada/gaceta) | ✅ Presente | ⚠️ Presente (línea 1) | ❌ No | Portada y índices |
| Página 2-3 | ✅ Presente | ⚠️ Parcial | ❌ No | Contenido de portada |
| Página 4-5 | ✅ Presente | ✅ Presente | ⚠️ Parcial | Decreto y inicio |
| Página 6-10 | ✅ Presente | ✅ Presente | ❌ No | Cuerpo inicial |
| Página 11-50 | ✅ Presente | ✅ Presente | ❌ No | Desarrollo de capítulos |
| Página 51-100 | ✅ Presente | ✅ Presente | ❌ No | Continuación |
| Página 101-150 | ✅ Presente | ✅ Presente | ❌ No | Más contenido |
| Página 151-200 | ✅ Presente | ✅ Presente | ❌ No | Tablas y cuadros |
| Página 201-250 | ✅ Presente | ✅ Presente | ❌ No | Tablas de población |
| Página 251-300 | ✅ Presente | ✅ Presente | ❌ No | Más tablas |
| Página 301-316 | ✅ Presente | ✅ Presente (314 total) | ❌ No | Últimas tablas y cierre |

### 3.3 Hallazgo crítico: Cobertura del JSON de chunks

| Componente | ¿Cubierto por 13 chunks? | Observación |
|---|---|---|
| Portada (páginas 1-3) | ❌ No | Solo índice en el chunk 1.1.1 |
| Índice (páginas 5-6) | ❌ No | Removido por `strip_toc_block()` |
| Capítulo I (Fundamentación) | ✅ Parcial | Chunks 1-5 contienen contenido |
| Cuadros 1-5 de población | ❌ No | Datos en chunks sueltos (1.43, 6.5, etc.) |
| Tablas de uso de suelo | ❌ No | No alcanzado por procesamiento |
| Lista inmuebles protegidos | ❌ No | No verificada en chunks |
| Gráficos y mapas | ❌ No | Solo títulos referenciados |
| Páginas 301-316 | ❌ No | Fuera del alcance del procesamiento actual |

### 3.4 Determinación de cobertura

- **PDF → TXT extraído**: ✅ **100% cobertura** — Todos los 316 páginas del PDF están presentes en el extracted.txt con sus marcadores PAGE.
- **PDF → TXT revisado**: ✅ **99.37% cobertura** — 314 de 316 páginas presentes. Las 2 páginas faltantes probablemente son de las secciones finales o páginas de índice que se fusionaron en el proceso de revisión manual.
- **PDF → JSON de chunks**: ❌ **Aprox. 5-10% cobertura** — Los 13 chunks solo cubren los primeros capítulos (I y parte de la estructura) y algunos cuadros de población. El resto del documento (tablas de uso de suelo, listas de inmuebles, gráficos finales) no fue procesado en el JSON actual.

### 3.5 Conclusión de la contradicción

La aparente contradicción se resuelve así:
- El parser pre-M1.1 procesa documentos de "flujo continuo" (pocas líneas, un renglón por página)
- El `reviewed.txt` de 39 líneas es el resultado de limpieza y estructura manual, no una línea por página
- El `extracted.txt` de 18,604 líneas es la extracción PyPDF2 completa página por página
- Los 13 chunks JSON cubren solamente una fracción del documento — específicamente los primeros capítulos y cuadros de población que el parser fue capaz de estructurar
- **M1 no puede cerrarse** basándose únicamente en los 13 chunks, porque estos no representan la totalidad del documento

## 4. Localización yvalidación de la Tabla 15

Vamos a localizar la Tabla 15 directamente en el PDF y el TXT.
<tool_call>
<function=run_commands>
<parameter=commands>
["python3 -c \"\nimport re\ntext = open('/home/ismael/todo-derecho-vecino/leyes_cdmx/PDDU-CUAUHTÉMOC_reviewed.txt').read()\n# Buscar tablas numeradas o cuadros\npatterns = [\n    r'Cuadro \\d+',\n    r'Tabla \\d+',\n    r'Cuadro \\d+\\.\\d+',\n]\nfor p in patterns:\n    matches = re.findall(p, text)\n    print(f'{p}: {matches[:5]}')\n\" 2>/dev/null || echo 'python3 failed'"]