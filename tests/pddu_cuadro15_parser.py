#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Parser del Cuadro 15 del PDDU-Cuauhtémoc (Tabla de Usos del Suelo en Suelo Urbano)
==================================================================================

Recuperación geométrica de la matriz de compatibilidad directamente del PDF
fuente `leyes_cdmx/PDDU-CUAUHTÉMOC.pdf` (páginas físicas 64 a 74).

Método (adaptado del procedimiento usado para la Tabla 22 del PPCU Hipódromo,
ver `tests/ppcu_parser_proto.py` y `auditoria_PPCU_tabla_22.md`):

1. La matriz es una tabla vectorial: los límites de filas y columnas son
   rellenos delgados (rectángulos de altura o anchura < 1.5 pt) y los estados
   de compatibilidad son rellenos grises (RGB ~0.753) dentro de las celdas.
2. La simbología declarada en el propio PDF (página 64) es:
   caja blanca/sin relleno = Uso Permitido; caja gris = Uso Prohibido.
3. Para cada página se reconstruyen las filas (líneas horizontales que cruzan
   las columnas de zonificación) y, para cada celda de zonificación, se mide
   la cobertura del relleno gris: cobertura alta = prohibido, cobertura nula
   = permitido, cobertura parcial = `por validar` (requiere revisión humana).
4. Las columnas de clasificación (clasificación, categoría, subcategoría,
   actividad) son celdas fusionadas: se reconstruyen por regiones delimitadas
   por las líneas que cruzan cada columna y se heredan entre páginas cuando
   la celda fusionada continúa de una página a la siguiente.
5. Los números de nota (1, 2, ...) dentro de las celdas de zonificación se
   conservan tal cual en `notas_celda`, y las notas al pie de cada página se
   capturan literalmente en `notas_pagina`.

ALCANCE: exclusivamente recuperación local. No modifica el reviewed.txt, el
extracted.txt, chunks, embeddings, Aurora, Lambda ni infraestructura.
Conserva `needs_review = true` en todas las filas.

Salida: JSON estructurado a `leyes_cdmx/PDDU-CUAUHTÉMOC_cuadro_15.json`
(esquema de filas análogo a `PPCU_Hipodromo_tabla_22.json`, con campos
adicionales para no perder las notas de celda).
"""

from __future__ import annotations

import json
import re
import sys
import warnings
from collections import defaultdict
from pathlib import Path

warnings.filterwarnings("ignore")

import pymupdf  # type: ignore

REPO = Path(__file__).resolve().parent.parent
PDF_PATH = REPO / "leyes_cdmx" / "PDDU-CUAUHTÉMOC.pdf"
DEFAULT_OUT = REPO / "leyes_cdmx" / "PDDU-CUAUHTÉMOC_cuadro_15.json"

# Páginas físicas (1-based) que contiene la matriz del Cuadro 15.
PAGE_START = 64
PAGE_END = 74

DOCUMENTO_ID = "ppdu_cuauhtemoc"
TABLA_ID = "cuadro_15"
TITULO_LITERAL = "Cuadro 15. Tabla de Usos del Suelo en Suelo Urbano"

# Zonificaciones del Cuadro 15, de izquierda a derecha (verificadas en el
# encabezado de la página 64 del PDF; la séptima es CB, Centro de Barrio,
# distinta del HCS del PPCU Hipódromo).
ZONAS = ["H", "HO", "HC", "HM", "CB", "E", "EA"]
LEYENDAS_ZONAS = {
    "H": "Habitacional",
    "HO": "Habitacional con Oficinas",
    "HC": "Habitacional con Comercio en P. B.",
    "HM": "Habitacional Mixto",
    "CB": "Centro de Barrio",
    "E": "Equipamiento",
    "EA": "Espacios Abiertos",
}

NOTAS_GENERALES = [
    "1. Los usos que no están señalados en esta tabla, se sujetarán al procedimiento establecido en el Reglamento de la Ley de Desarrollo Urbano del Distrito Federal.",
    "2. Los equipamientos públicos existentes, quedan sujetos a lo dispuesto por el Art. 3º-fracción IV- de la Ley de Desarrollo Urbano del Distrito Federal; así como las disposiciones aplicables sobre bienes inmuebles públicos.",
    "3. La presente Tabla de Usos del Suelo no aplica para los cinco Programas Parciales, ya que éstos cuentan con normatividad específica.",
]

SIMBOLOGIA = {
    "caja_sin_relleno": "Uso Permitido",
    "caja_gris": "Uso Prohibido",
}

# Columnas de texto (rangos x en puntos). Verificados contra la retícula
# vectorial de las páginas 64-74.
COL_CLASIF = (52, 74)
COL_CATEGORIA = (74, 110)
COL_SUBCAT = (110, 216)
COL_ACTIVIDAD = (216, 395)

# Umbral de cobertura del relleno gris para declarar `prohibido`.
GRAY_ON = 0.50
GRAY_OFF = 0.05

NOTE_RE = re.compile(r"^\d{1,2}$")
FOOTNOTE_RE = re.compile(r"^(\d{1,2})\.\-\s*(.*)$")


def _cluster(values, tol=3):
    """Agrupa valores numéricos cercanos (líneas de 1 px de diferencia)."""
    out = []
    for v in sorted(values):
        if out and v - out[-1][-1] <= tol:
            out[-1].append(v)
        else:
            out.append([v])
    return [sum(g) / len(g) for g in out]


def _rect_union_area(rects):
    """Área de la unión de rectángulos [(x0,y0,x1,y1)] vía compresión de coordenadas."""
    if not rects:
        return 0.0
    xs = sorted({r[0] for r in rects} | {r[2] for r in rects})
    area = 0.0
    for i in range(len(xs) - 1):
        x0, x1 = xs[i], xs[i + 1]
        ys = []
        for r in rects:
            if r[0] <= x0 and r[2] >= x1:
                ys.append((r[1], r[3]))
        ys.sort()
        cur_lo, cur_hi = None, None
        span = 0.0
        for lo, hi in ys:
            if cur_lo is None:
                cur_lo, cur_hi = lo, hi
            elif lo <= cur_hi:
                cur_hi = max(cur_hi, hi)
            else:
                span += cur_hi - cur_lo
                cur_lo, cur_hi = lo, hi
        if cur_lo is not None:
            span += cur_hi - cur_lo
        area += (x1 - x0) * span
    return area


class PaginaMatriz:
    """Extracción de retícula, palabras y celdas grises de una página."""

    def __init__(self, page: "pymupdf.Page", pno: int):
        self.pno = pno
        self.page = page
        hlines, vlines, grays = [], [], []
        for dr in page.get_drawings():
            r = dr["rect"]
            fill = dr.get("fill")
            if fill is not None and abs(fill[0] - 0.753) < 0.02 and r.width > 2 and r.height > 2:
                grays.append((r.x0, r.y0, r.x1, r.y1))
                continue
            if r.height < 1.5 and r.width > 5:
                hlines.append((r.x0, r.y0, r.x1, r.y1))
            elif r.width < 1.5 and r.height > 5:
                vlines.append((r.x0, r.y0, r.x1, r.y1))
        self.hlines = hlines
        self.vlines = vlines
        self.grays = grays
        # Líneas de fila: horizontales cuyo conjunto de segmentos cruza las
        # columnas de zonificación. Dentro de las celdas grises el separador
        # de fila se dibuja como línea gris segmentada (con huecos), por lo
        # que debe evaluarse la unión de los segmentos al mismo y.
        self.row_ys = self._row_boundary_ys(hlines)
        # Líneas de columna de zonificación.
        self.zone_xs = _cluster(
            [v[0] for v in vlines if 390 <= v[0] <= 565]
        )
        # Palabras agrupadas por línea lógica (soporta texto rotado). Cada
        # palabra conserva su propio centro para poder repartir líneas que
        # abarcan dos columnas contiguas.
        lines = defaultdict(list)
        for w in page.get_text("words"):
            x0, y0, x1, y1, word, bno, lno, wno = w
            lines[(bno, lno)].append((wno, x0, y0, x1, y1, word))
        self.word_lines = []
        for key in sorted(lines):
            ws = sorted(lines[key])
            x0 = min(w[1] for w in ws)
            y0 = min(w[2] for w in ws)
            x1 = max(w[3] for w in ws)
            y1 = max(w[4] for w in ws)
            words = [
                {
                    "text": w[5],
                    "cx": (w[1] + w[3]) / 2,
                    "cy": (w[2] + w[4]) / 2,
                }
                for w in ws
            ]
            # Línea vertical (texto rotado 90º): la caja es más alta que ancha.
            vertical = (y1 - y0) > (x1 - x0) * 1.2
            self.word_lines.append(
                {"bbox": (x0, y0, x1, y1), "cy": (y0 + y1) / 2, "cx": (x0 + x1) / 2,
                 "vertical": vertical, "words": words}
            )

    @staticmethod
    def _row_boundary_ys(hlines):
        """Ys de frontera de fila: unión de segmentos horizontales al mismo y
        que cubre desde la columna de actividad hasta el borde derecho."""
        by_y = defaultdict(list)
        for h in hlines:
            by_y[round(h[1])].append((h[0], h[2]))
        ys = []
        for y in sorted(by_y):
            segs = sorted(by_y[y])
            x0 = segs[0][0]
            x1 = max(s[1] for s in segs)
            if x0 <= COL_ACTIVIDAD[0] + 2 and x1 >= 558:
                ys.append(float(y))
        return _cluster(ys)

    def body_top(self) -> float:
        """Y de la primera línea de fila bajo el rótulo CLASIFICACIÓN."""
        hits = self.page.search_for("CLASIFICACIÓN DE USOS DEL SUELO")
        ref_y = max(h.y1 for h in hits) if hits else 0.0
        below = [y for y in self.row_ys if y > ref_y - 2]
        return below[0] if below else self.row_ys[0]

    def body_bottom(self) -> float:
        """Y de la última línea de fila (borde inferior de la tabla en la página)."""
        return max(self.row_ys)

    def rows(self):
        top, bottom = self.body_top(), self.body_bottom()
        ys = [y for y in self.row_ys if top - 1 <= y <= bottom + 1]
        out = []
        for a, b in zip(ys, ys[1:]):
            if b - a > 2:
                out.append((a, b))
        return out

    def regions(self, col, row_ys, boundary_test):
        """Regiones fusionadas de una columna: lista de (y0, y1) delimitadas por
        las líneas horizontales que cruzan esa columna."""
        cuts = [row_ys[0]]
        for y in row_ys[1:-1]:
            if boundary_test(y):
                cuts.append(y)
        cuts.append(row_ys[-1])
        return [(a, b) for a, b in zip(cuts, cuts[1:]) if b - a > 2]

    def text_in(self, col, y0, y1):
        cx0, cx1 = col
        horiz, vert = [], []
        for wl in self.word_lines:
            if not (y0 <= wl["cy"] <= y1):
                continue
            sel = [w["text"] for w in wl["words"] if cx0 < w["cx"] < cx1]
            if not sel:
                continue
            if wl["vertical"]:
                vert.append((round(wl["cx"], 1), sel))
            else:
                horiz.append((round(wl["cy"], 1), sel))
        # Horizontales: de arriba hacia abajo. Verticales (rotadas): de
        # izquierda a derecha; dentro de cada línea, PyMuPDF ya entrega las
        # palabras en orden de lectura (de abajo hacia arriba).
        horiz.sort(key=lambda p: p[0])
        vert.sort(key=lambda p: p[0])
        ordered = [sel for _, sel in horiz] + [sel for _, sel in vert]
        return " ".join(t for sel in ordered for t in sel)

    def gray_coverage(self, x0, y0, x1, y1) -> float:
        cell = (x0, y0, x1, y1)
        area = (x1 - x0) * (y1 - y0)
        if area <= 0:
            return 0.0
        inter = []
        for g in self.grays:
            gx0, gy0, gx1, gy1 = g
            ix0, iy0 = max(x0, gx0), max(y0, gy0)
            ix1, iy1 = min(x1, gx1), min(y1, gy1)
            if ix1 > ix0 and iy1 > iy0:
                inter.append((ix0, iy0, ix1, iy1))
        return _rect_union_area(inter) / area

    def zone_boundaries(self):
        """Parejas (x0, x1) de las 7 columnas de zonificación."""
        xs = self.zone_xs
        if len(xs) < 8:
            # Ajuste por tolerancia: la retícula es estable entre páginas.
            base = [395, 419, 442, 466, 489, 513, 537, 560]
            return [(base[i], base[i + 1]) for i in range(7)]
        return [(xs[i], xs[i + 1]) for i in range(7)]

    def footnotes(self):
        """Notas al pie bajo el borde inferior de la tabla, literales."""
        bottom = self.body_bottom()
        lines = [wl for wl in self.word_lines if wl["bbox"][1] > bottom + 1]
        lines.sort(key=lambda wl: (round(wl["bbox"][1]), wl["bbox"][0]))
        joined = []
        for wl in lines:
            text = " ".join(w["text"] for w in wl["words"])
            if joined and abs(wl["bbox"][1] - joined[-1]["y"]) < 3:
                joined[-1]["text"] += " " + text
            else:
                joined.append({"y": wl["bbox"][1], "text": text})
        notes = []
        for ln in joined:
            m = FOOTNOTE_RE.match(ln["text"].strip())
            if m:
                notes.append({"numero": int(m.group(1)), "texto": m.group(2).strip(),
                              "pagina": self.pno})
            elif notes:
                # Continuación de la nota anterior (línea envuelta).
                notes[-1]["texto"] += " " + ln["text"].strip()
        return notes


def extraer_cuadro15(pdf_path: Path = PDF_PATH):
    """Extrae el Cuadro 15 completo. Devuelve (filas, notas_pagina, advertencias)."""
    doc = pymupdf.open(str(pdf_path))
    filas = []
    notas_pagina = []
    advertencias = []
    carry = {"clasificacion": "", "categoria": "", "subcategoria": ""}
    fila_num = 0

    for pno in range(PAGE_START, PAGE_END + 1):
        pag = PaginaMatriz(doc[pno - 1], pno)
        row_ys = [y for y in pag.row_ys]
        rows = pag.rows()
        zone_cols = pag.zone_boundaries()
        if len(zone_cols) != 7:
            advertencias.append(f"p{pno}: retícula de zonificaciones incompleta: {zone_cols}")

        # Regiones fusionadas por columna de texto.
        def cross(col):
            def test(y):
                for h in pag.hlines:
                    if abs(h[1] - y) <= 2 and h[0] <= col[0] + 2 and h[2] >= col[1] - 2:
                        return True
                return False
            return test

        reg_clasif = pag.regions(COL_CLASIF, row_ys, cross(COL_CLASIF))
        reg_cat = pag.regions(COL_CATEGORIA, row_ys, cross(COL_CATEGORIA))
        reg_sub = pag.regions(COL_SUBCAT, row_ys, cross(COL_SUBCAT))
        reg_act = pag.regions(COL_ACTIVIDAD, row_ys, cross(COL_ACTIVIDAD))

        def value_at(regions, col, y):
            for a, b in regions:
                if a <= y <= b:
                    return pag.text_in(col, a, b)
            return ""

        for (ry0, ry1) in rows:
            cy = (ry0 + ry1) / 2
            clasif = value_at(reg_clasif, COL_CLASIF, cy)
            categoria = value_at(reg_cat, COL_CATEGORIA, cy)
            subcat = value_at(reg_sub, COL_SUBCAT, cy)
            actividad = value_at(reg_act, COL_ACTIVIDAD, cy)

            if clasif:
                carry["clasificacion"] = clasif
            if categoria:
                carry["categoria"] = categoria
            if subcat:
                carry["subcategoria"] = subcat
            if not actividad:
                advertencias.append(
                    f"p{pno}: fila y={ry0:.0f}-{ry1:.0f} sin texto de actividad "
                    f"(heredadas: clasif={carry['clasificacion']!r})"
                )
                continue

            fila_num += 1
            zonificaciones = {}
            notas_celda = {}
            for zi, (zx0, zx1) in enumerate(zone_cols):
                zona = ZONAS[zi] if zi < len(ZONAS) else f"col_{zi}"
                cov = pag.gray_coverage(zx0 + 1, ry0 + 1, zx1 - 1, ry1 - 1)
                if cov >= GRAY_ON:
                    estado = "prohibido"
                elif cov <= GRAY_OFF:
                    estado = "permitido"
                else:
                    estado = "por validar"
                    advertencias.append(
                        f"p{pno}: cobertura gris parcial ({cov:.2f}) en {zona}, "
                        f"fila y={ry0:.0f}-{ry1:.0f}, actividad={actividad[:50]!r}"
                    )
                zonificaciones[zona] = estado
                # Números de nota dentro de la celda (por palabra, no por
                # línea: una línea visual puede abarcar dos celdas).
                notas = []
                for wl in pag.word_lines:
                    if not (ry0 < wl["cy"] < ry1):
                        continue
                    for w in wl["words"]:
                        if zx0 < w["cx"] < zx1:
                            tok = w["text"].strip()
                            if NOTE_RE.match(tok):
                                notas.append(int(tok))
                            else:
                                advertencias.append(
                                    f"p{pno}: token inesperado {tok!r} en celda {zona}, "
                                    f"fila y={ry0:.0f}-{ry1:.0f}, actividad={actividad[:50]!r}"
                                )
                if notas:
                    notas_celda[zona] = sorted(set(notas))

            filas.append({
                "fila_id": f"cuadro15_fila_{fila_num:03d}",
                "clasificacion": carry["clasificacion"],
                "categoria": carry["categoria"],
                "subcategoria": carry["subcategoria"],
                "actividad_original": actividad,
                "zonificaciones": zonificaciones,
                "notas_celda": notas_celda,
                "fuente": {"archivo": PDF_PATH.name, "paginas": [pno]},
                "needs_review": True,
            })

        fp = pag.footnotes()
        notas_pagina.extend(fp)

    return filas, notas_pagina, advertencias


def _sha256(path: Path) -> str:
    import hashlib

    h = hashlib.sha256()
    h.update(path.read_bytes())
    return h.hexdigest()


def construir_documento(filas, notas_pagina, advertencias):
    return {
        "documento_id": DOCUMENTO_ID,
        "tabla_id": TABLA_ID,
        "titulo_literal": TITULO_LITERAL,
        "pdf_fuente": {
            "archivo": PDF_PATH.name,
            "paginas": [PAGE_START, PAGE_END],
            "sha256": _sha256(PDF_PATH),
        },
        "metodo": (
            "Recuperación geométrica de la matriz vectorial del PDF (retícula y "
            "rellenos grises) con PyMuPDF; estados literales según la simbología "
            "del propio cuadro: caja sin relleno = Uso Permitido, caja gris = "
            "Uso Prohibido. Cobertura gris parcial se marca 'por validar'."
        ),
        "simbologia": SIMBOLOGIA,
        "zonificaciones": LEYENDAS_ZONAS,
        "notas_generales": NOTAS_GENERALES,
        "notas_pagina": notas_pagina,
        "filas": filas,
        "advertencias": advertencias,
        "needs_review": True,
    }


def main(argv=None):
    argv = argv or sys.argv[1:]
    out_path = Path(argv[0]) if argv else DEFAULT_OUT
    filas, notas_pagina, advertencias = extraer_cuadro15()
    doc = construir_documento(filas, notas_pagina, advertencias)
    out_path.write_text(
        json.dumps(doc, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(f"filas={len(filas)} notas_pagina={len(notas_pagina)} "
          f"advertencias={len(advertencias)} -> {out_path}")
    return doc


if __name__ == "__main__":
    main()
