#!/usr/bin/env python3
"""Parser de tablas de texto del PDDU-Cuauhtémoc (fuente: PDF).

Recupera, con PyMuPDF, tres tablas normativas distintas del PDF
`leyes_cdmx/PDDU-CUAUHTÉMOC.pdf` (fuente definitiva). Conserva la
literalidad del texto y la procedencia por página. No infiere celdas.

Tablas soportadas:
- Tabla "Inmuebles con uso autorizado" (Norma de Ordenación Particular para
  Predios con Normatividad Específica), páginas físicas 89-93, filas 1-63.
- Cuadro 16. Normas de Ordenación sobre Vialidad, páginas físicas 93-94,
  filas 1-5.
- Cuadro 17. Plazos de ejecución de acciones: parte A (tabla de plazos,
  p. 97) y parte B (Programa/Subprograma/Ubicación/Plazos, pp. 98-107,
  segmentación por espacios verticales porque el PDF no trae reglas).

Salida: JSON en leyes_cdmx/. Estado de revisión: needs_review=true.
"""

import hashlib
import json
import re
import sys
from pathlib import Path

import pymupdf

REPO = Path(__file__).resolve().parent.parent
PDF = REPO / "leyes_cdmx" / "PDDU-CUAUHTÉMOC.pdf"
OUT = REPO / "leyes_cdmx"

DOCUMENTO_ID = "ppdu_cuauhtemoc"
X_MAX = 560.0


def sha256_pdf():
    h = hashlib.sha256()
    with open(PDF, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def page_spans(page):
    """Spans (y0, x0, x1, texto) de una página, ordenados por (y, x)."""
    spans = []
    d = page.get_text("dict")
    for b in d["blocks"]:
        if b.get("type") != 0:
            continue
        for l in b["lines"]:
            if l["dir"] != (1.0, 0.0):
                continue
            for s in l["spans"]:
                t = s["text"].strip()
                if not t:
                    continue
                x0, y0, x1, y1 = s["bbox"]
                spans.append({"y0": y0, "y1": y1, "x0": x0, "x1": x1, "text": t})
    spans.sort(key=lambda s: (round(s["y0"], 1), s["x0"]))
    return spans


def hrules(page, min_width=200.0):
    """Reglas horizontales (y, x0, x1) de una página; une segmentos al mismo y."""
    found = []
    for dr in page.get_drawings():
        for item in dr["items"]:
            if item[0] == "l":
                p1, p2 = item[1], item[2]
                if abs(p1.y - p2.y) < 0.5 and abs(p1.x - p2.x) >= min_width:
                    found.append((p1.y, min(p1.x, p2.x), max(p1.x, p2.x)))
            elif item[0] == "re":
                r = item[1]
                if r.height < 2 and r.width >= min_width:
                    found.append((r.y0, r.x0, r.x1))
    merged = {}
    for y, x0, x1 in found:
        key = round(y, 0)
        entry = merged.setdefault(key, [y, x0, x1])
        entry[1] = min(entry[1], x0)
        entry[2] = max(entry[2], x1)
    return sorted((v[0], v[1], v[2]) for v in merged.values())


def col_of(x0, bounds):
    """Índice de columna según el x inicial del span."""
    for i, (a, b) in enumerate(bounds):
        if a <= x0 < b:
            return i
    return None


def band_text(spans, y_top, y_bot, bounds):
    """Texto por columna para los spans con y0 en (y_top, y_bot]."""
    cols = {i: [] for i in range(len(bounds))}
    for s in spans:
        if not (y_top < s["y0"] <= y_bot):
            continue
        c = col_of(s["x0"], bounds)
        if c is None:
            continue
        cols[c].append(s)
    out = {}
    for c, items in cols.items():
        items.sort(key=lambda s: (round(s["y0"], 0), s["x0"]))
        # une líneas: cortes de línea dentro de la celda se unen con espacio
        texto = " ".join(s["text"] for s in items)
        texto = re.sub(r"\s+", " ", texto).strip()
        out[c] = texto
    return out


def parse_ruled_table(doc, pages_1idx, bounds, header_words, numeric_first_col=False):
    """Tabla con reglas horizontales completas (inmuebles y Cuadro 16).

    Devuelve (filas, advertencias). Cada fila: dict columna->texto + paginas.
    Con numeric_first_col=True, la primera banda cuya primera columna tenga
    texto no numérico cierra la tabla (evita arrastrar bandas ajenas).
    """
    rows = []
    warnings = []
    pairs = [rng for _, rng in bounds]
    names = [name for name, _ in bounds]
    for pno in pages_1idx:
        page = doc[pno - 1]
        spans = page_spans(page)
        rules = hrules(page)
        ys = [r[0] for r in rules]
        if not ys:
            warnings.append(f"p.{pno}: sin reglas horizontales; tabla no segmentada")
            continue
        bands = list(zip(ys[:-1], ys[1:]))
        # localiza la banda de encabezado (contiene las palabras del header)
        start = 0
        for i, (a, b) in enumerate(bands):
            t = band_text(spans, a, b, pairs)
            joined = " ".join(t.values()).lower()
            if all(w.lower() in joined for w in header_words):
                start = i + 1
                break
        for a, b in bands[start:]:
            t = band_text(spans, a, b, pairs)
            if not any(t.values()):
                continue
            first = t[0].strip()
            if numeric_first_col and first and not first.isdigit():
                break  # fin de la tabla numerada en esta página
            fila = {name: t[i] for i, name in enumerate(names)}
            fila["_y"] = (round(a, 1), round(b, 1))
            fila["_pagina"] = pno
            rows.append(fila)
    return rows, warnings


def bounds_names(bounds):
    return [n for n, _ in bounds]


def parse_cuadro17_plazos(doc):
    """Cuadro 17 parte A: tabla Plazo / No. de años / Año (p. 97)."""
    page = doc[96]
    spans = page_spans(page)
    pairs = [(50, 300), (300, 410), (410, X_MAX)]
    rows = []
    for a, b in [(217.0, 229.0), (229.0, 241.0), (241.0, 253.5), (253.5, 265.5)]:
        t = band_text(spans, a, b, pairs)
        if t[0].lower().startswith("plazo"):
            continue  # banda de encabezado
        rows.append({
            "plazo": t[0],
            "no_de_anios": t[1],
            "anio": t[2],
            "_pagina": 97,
        })
    return rows


def vrules(page, min_height=50.0, tol=3.0):
    """Reglas verticales (x, y0, y1) de una página; agrupa x cercanos."""
    found = []
    for dr in page.get_drawings():
        for item in dr["items"]:
            if item[0] == "l":
                p1, p2 = item[1], item[2]
                if abs(p1.x - p2.x) < 0.5 and abs(p1.y - p2.y) >= min_height:
                    found.append((p1.x, min(p1.y, p2.y), max(p1.y, p2.y)))
            elif item[0] == "re":
                r = item[1]
                if r.width < 2 and r.height >= min_height:
                    found.append((r.x0, r.y0, r.y1))
    merged = {}
    for x, y0, y1 in found:
        key = None
        for k in merged:
            if abs(k - x) <= tol:
                key = k
                break
        if key is None:
            key = x
            merged[key] = [y0, y1]
        else:
            merged[key][0] = min(merged[key][0], y0)
            merged[key][1] = max(merged[key][1], y1)
    return sorted((x, v[0], v[1]) for x, v in merged.items())


SECTION_HEAD_RE = re.compile(r"^\s*(?:\d+(?:\.\d+)+\s+\S|[IVX]+\s+[A-ZÁÉÍÓÚ])")


def parse_cuadro17_programas(doc, pages_1idx):
    """Cuadro 17 parte B: Programa/Subprograma/Ubicación/Plazos (pp. 98-107).

    Con umbrales finos (vrules min_height=8, hrules min_width=100) el PDF
    SÍ trae rejilla en estas páginas: 5 reglas verticales de columna y
    reglas horizontales de fila (parciales cuando hay celdas fusionadas).
    Filas = bandas entre reglas horizontales consecutivas; cada span se
    asigna a la banda que contiene su centro vertical y a la columna por
    su x inicial. El encabezado repetido se descarta; las bandas entre
    tablas (p. ej. p.102 tiene dos tablas separadas por texto narrativo)
    se detectan por spans de ancho completo y se documentan literalmente.
    Las celdas fusionadas dejan filas de continuación con celdas vacías,
    marcadas con nota para revisión humana.
    """
    names = ["programa", "subprograma", "ubicacion", "plazos_ejecucion"]
    hwords = {"Programa", "Subprograma", "Ubicación", "Plazos", "de",
              "Ejecución"}
    rows = []
    narrativas = []
    warnings = []
    for pno in pages_1idx:
        if pno == 105:
            warnings.append(
                "p.105: página sin rejilla de tabla; contiene una lista de "
                "acciones bajo 'Conservación patrimonial y paisaje urbano' "
                "(parcialmente duplicada en p.106); se documenta aparte")
            continue
        page = doc[pno - 1]
        spans = [s for s in page_spans(page) if s["y0"] > 55]
        vr = vrules(page, min_height=8)
        hr = hrules(page, min_width=100)
        xs = [x for x, _, _ in vr]
        if len(xs) < 5 or len(hr) < 2:
            warnings.append(
                f"p.{pno}: rejilla incompleta ({len(xs)} reglas verticales, "
                f"{len(hr)} horizontales); página omitida")
            continue
        pairs = list(zip(xs[:-1], xs[1:]))
        ys = []
        for y, _, _ in sorted(hr):
            if not ys or y - ys[-1] > 3.0:
                ys.append(y)
        bandas = []
        for a, b in zip(ys[:-1], ys[1:]):
            dentro = [s for s in spans
                      if a <= (s["y0"] + s["y1"]) / 2.0 < b]
            if not dentro:
                continue
            texto = " ".join(s["text"] for s in dentro)
            if any((s["x1"] - s["x0"]) > 300 for s in dentro):
                tipo = "narrativa"
            elif set(texto.split()) <= hwords:
                tipo = "encabezado"
            else:
                tipo = "tabla"
            bandas.append((a, b, dentro, tipo))
        # zonas narrativas: spans fuera de bandas de tabla/encabezado
        def en_banda(s, tipos):
            c = (s["y0"] + s["y1"]) / 2.0
            return any(t in tipos and a <= c < b for a, b, _, t in bandas)
        fuera = [s for s in spans if not en_banda(s, {"tabla", "encabezado"})]
        if fuera:
            fuera.sort(key=lambda s: (s["y0"], s["x0"]))
            parrafos = []
            cur = []
            first_y0 = None
            last_y0 = None
            for s in fuera:
                if cur and s["y0"] - last_y0 > 8.0:
                    parrafos.append((first_y0, re.sub(r"\s+", " ", " ".join(cur)).strip()))
                    cur = []
                if not cur:
                    first_y0 = s["y0"]
                cur.append(s["text"])
                last_y0 = s["y0"]
            if cur:
                parrafos.append((first_y0, re.sub(r"\s+", " ", " ".join(cur)).strip()))
            if parrafos:
                narrativas.append({"pagina": pno, "parrafos": [
                    {"y_aprox": round(y, 1), "texto": t} for y, t in parrafos]})
        # filas por banda de tabla
        for a, b, dentro, tipo in bandas:
            if tipo != "tabla":
                continue
            t = {i: [] for i in range(len(pairs))}
            perdidos = []
            for s in sorted(dentro, key=lambda s: (s["y0"], s["x0"])):
                c = col_of(s["x0"], pairs)
                if c is None:
                    perdidos.append(s["text"])
                    continue
                t[c].append(s["text"])
            if perdidos:
                warnings.append(
                    f"p.{pno}: texto dentro de banda de tabla sin columna "
                    f"asignada: {perdidos}")
            fila = {}
            for i, name in enumerate(names):
                fila[name] = re.sub(r"\s+", " ", " ".join(t[i])).strip()
            fila["_pagina"] = pno
            fila["_y_aprox"] = round(min(s["y0"] for s in dentro), 1)
            rows.append(fila)
    for fila in rows:
        if not fila["programa"]:
            fila["nota"] = "celda Programa vacía en la banda; posible celda fusionada con la fila anterior"
    return rows, narrativas, warnings


def parse_cuadro17_lista_p105(doc):
    """p. 105: lista de acciones a una columna, literal, agrupada por párrafo."""
    page = doc[104]
    spans = [s for s in page_spans(page) if s["y0"] > 55]
    items = []
    cur = []
    last_y0 = None
    for s in sorted(spans, key=lambda s: (s["y0"], s["x0"])):
        if cur and s["y0"] - last_y0 > 8.0:
            items.append(re.sub(r"\s+", " ", " ".join(cur)).strip())
            cur = []
        cur.append(s["text"])
        last_y0 = s["y0"]
    if cur:
        items.append(re.sub(r"\s+", " ", " ".join(cur)).strip())
    # el primer ítem es el título del bloque
    return {"titulo_bloque": items[0] if items else "", "acciones": items[1:]}


def base_meta(titulo, tabla_id, paginas, metodo, advertencias=None):
    return {
        "documento_id": DOCUMENTO_ID,
        "documento": "Programa Delegacional de Desarrollo Urbano de Cuauhtémoc",
        "tabla_id": tabla_id,
        "titulo_literal": titulo,
        "fuente": {
            "archivo": PDF.name,
            "paginas": paginas,
            "sha256": sha256_pdf(),
        },
        "metodo": metodo,
        "needs_review": True,
        "advertencias": advertencias or [],
    }


def parse_inmuebles(doc):
    bounds = [("no", (50, 77.5)), ("ubicacion", (77.5, 305)), ("uso_autorizado", (305, X_MAX))]
    rows, warnings = parse_ruled_table(
        doc, [89, 90, 91, 92, 93], bounds,
        header_words=["No.", "Ubicación", "Uso Autorizado"], numeric_first_col=True)
    out = []
    for r in rows:
        out.append({
            "no": r["no"],
            "ubicacion": r["ubicacion"],
            "uso_autorizado": r["uso_autorizado"],
            "fuente": {"archivo": PDF.name, "pagina": r["_pagina"]},
        })
    return out, warnings


def parse_cuadro16(doc):
    bounds = [("no", (50, 84)), ("vialidad", (84, 177)), ("tramo", (177, 325.5)),
              ("usos_permitido", (325.5, X_MAX))]
    rows, warnings = parse_ruled_table(
        doc, [93, 94], bounds,
        header_words=["Vialidad", "Tramo", "Usos Permitido"])
    out = []
    for r in rows:
        out.append({
            "no": r["no"],
            "vialidad": r["vialidad"],
            "tramo": r["tramo"],
            "usos_permitido": r["usos_permitido"],
            "fuente": {"archivo": PDF.name, "pagina": r["_pagina"]},
        })
    return out, warnings


def main():
    doc = pymupdf.open(PDF)
    warnings_all = {}

    # --- Inmuebles con uso autorizado ---
    inmuebles, w1 = parse_inmuebles(doc)
    meta = base_meta(
        "Norma de Ordenación Particular para Predios con Normatividad Específica "
        "(inmuebles con uso autorizado)",
        "inmuebles_uso_autorizado",
        {"inicio": 89, "fin": 93},
        "PyMuPDF: reglas horizontales completas delimitan bandas de fila; "
        "asignación de columnas por rango de x (No. 50-80, Ubicación 80-305, "
        "Uso Autorizado 305-560). Texto literal sin normalizar contenido.",
        w1,
    )
    payload = {"metadatos": meta, "num_filas": len(inmuebles), "filas": inmuebles}
    (OUT / "PDDU-CUAUHTÉMOC_inmuebles_uso_autorizado.json").write_text(
        json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    warnings_all["inmuebles"] = w1

    # --- Cuadro 16 ---
    c16, w2 = parse_cuadro16(doc)
    meta = base_meta(
        "Cuadro 16. Normas de Ordenación sobre Vialidad",
        "cuadro_16",
        {"inicio": 93, "fin": 94},
        "PyMuPDF: reglas horizontales completas delimitan bandas de fila "
        "(une segmentos al mismo y); columnas por rango de x (No. 50-84, "
        "Vialidad 84-177, Tramo 177-325.5, Usos Permitido 325.5-560).",
        w2,
    )
    payload = {"metadatos": meta, "num_filas": len(c16), "filas": c16}
    (OUT / "PDDU-CUAUHTÉMOC_cuadro_16.json").write_text(
        json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    warnings_all["cuadro_16"] = w2

    # --- Cuadro 17 parte A ---
    c17a = parse_cuadro17_plazos(doc)
    # --- Cuadro 17 parte B ---
    c17b, c17n, w3 = parse_cuadro17_programas(doc, range(98, 108))
    c17c = parse_cuadro17_lista_p105(doc)
    meta = base_meta(
        "Cuadro 17. Plazos de ejecución de acciones",
        "cuadro_17",
        {"inicio": 97, "fin": 107},
        "Parte A (p. 97): bandas por coordenadas fijas. Parte B (pp. 98-107): "
        "rejilla del PDF con umbrales finos (reglas verticales con "
        "min_height=8, horizontales con min_width=100): filas = bandas entre "
        "reglas horizontales, cada span asignado por su centro vertical; "
        "columnas por reglas verticales por página. Celdas fusionadas: el "
        "texto queda en la banda de su centro y las filas de continuación "
        "quedan con celdas vacías marcadas con nota. p.105 sin rejilla se "
        "documenta como lista literal. Revisión humana recomendada en filas "
        "con nota.",
        w3 + ["parte B: celdas fusionadas divididas por bandas de reglas "
              "horizontales; las filas de continuación tienen celdas vacías "
              "con nota y deben revisarse contra el PDF antes de usar"],
    )
    payload = {
        "metadatos": meta,
        "parte_a_plazos": {"num_filas": len(c17a), "filas": c17a},
        "parte_b_programas": {"num_filas": len(c17b), "filas": c17b},
        "parte_b_listas_narrativas": c17n,
        "parte_c_lista_p105": c17c,
    }
    (OUT / "PDDU-CUAUHTÉMOC_cuadro_17.json").write_text(
        json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    warnings_all["cuadro_17"] = w3

    # --- Verificaciones básicas ---
    nums = [int(r["no"]) for r in inmuebles if r["no"].isdigit()]
    print(f"inmuebles: {len(inmuebles)} filas, numeros {min(nums)}..{max(nums)} "
          f"({'completos' if sorted(nums) == list(range(1, 64)) else 'INCOMPLETOS'})")
    nums16 = [int(r["no"]) for r in c16 if r["no"].isdigit()]
    print(f"cuadro_16: {len(c16)} filas, numeros {nums16}")
    print(f"cuadro_17: parte A {len(c17a)} filas, parte B {len(c17b)} filas")
    for k, w in warnings_all.items():
        for msg in w:
            print(f"AVISO [{k}] {msg}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
