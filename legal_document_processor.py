"""
legal_document_processor.py

Orquesta el pipeline de preprocesamiento de leyes de Todo Derecho Vecino:

  1. Toma el texto ya revisado manualmente (*_reviewed.txt, generado por
     pdf_text_extractor.py).
  2. Limpia marcadores de página y encabezados repetidos.
  3. Detecta la jerarquía del documento (Título / Capítulo / Sección) para
     dar contexto a cada artículo.
  4. Divide el texto en artículos y, dentro de cada uno, en fracciones.
  5. Enriquece cada fracción con:
       - sujetos_obligados candidatos, cruzando el texto de la fracción
         contra las entidades más frecuentes que detecta autoridad_ner.py
       - un tipo_disposicion candidato (Obligación / Prohibición /
         Definición / Sanción / Procedimiento), usando señales léxicas
         simples y las palabras clave de procedimiento_ner.py
  6. Exporta un JSON con el esquema de metadatos de la propuesta v4
     (sección 2.7), listo para generar embeddings.

Los campos inferidos automáticamente (sujetos_obligados, tipo_disposicion)
se marcan con "needs_review": true para que un humano los confirme --
el mismo espíritu del paso manual que ya existe en pdf_text_extractor.py.

Uso:
    python legal_document_processor.py leyes_cdmx/LEY_AMBIENTAL_DE_LA_CDMX_1.2_reviewed.txt \
        --titulo "Ley Ambiental de la Ciudad de México" \
        --fuente "https://data.consejeria.cdmx.gob.mx/portal_old/uploads/gacetas/..."
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
from dataclasses import dataclass, field, asdict
from typing import Optional

# --- Enriquecimiento opcional: si spaCy o el modelo en español no están
# disponibles, el pipeline sigue funcionando, solo sin sujetos_obligados
# automáticos (quedan como lista vacía y marcados para revisión). ---
try:
    from autoridad_ner import load_spanish_model, extract_actor_entities
    _NER_AVAILABLE = True
except Exception:  # pragma: no cover - spaCy o el modelo no instalados
    _NER_AVAILABLE = False

from procedimiento_ner import PROCEDURE_KEYWORDS


MESES = {
    "enero": 1, "febrero": 2, "marzo": 3, "abril": 4, "mayo": 5, "junio": 6,
    "julio": 7, "agosto": 8, "septiembre": 9, "octubre": 10,
    "noviembre": 11, "diciembre": 12,
}

PAGE_MARKER_RE = re.compile(r"---\s*PAGE\s+\d+\s*---")
# J-28 (2026-12-01): la fecha de publicación solo se toma de la portada del
# documento (encabezado "PUBLICADA/PUBLICADO EN LA GACETA OFICIAL ... EL ...").
# Antes el patrón corría sobre todo el texto y podía caer en fechas de leyes
# abrogadas citadas dentro del cuerpo o de los transitorios: en la Ley de
# Cultura Cívica 2.9 tomó "del 29 de diciembre de 2017" (la "EL" de "del") y
# en la Ley de Desarrollo Urbano habría tomado "29 de enero de 1996".
# Por eso extract_document_dates() solo busca dentro del encabezado.
PUBLICACION_RE = re.compile(
    r"PUBLICAD[OA]\s+EN\s+LA\s+GACETA\s+OFICIAL[^.]*?\bEL\s+(\d{1,2}(?:\s?\d)?)\s+DE\s+([A-ZÁÉÍÓÚa-záéíóú]+)\s+DE\s+(\d{4})",
    re.IGNORECASE,
)
REFORMA_RE = re.compile(
    r"[ÚU]ltima\s+reforma\s+publicada.{0,60}?el\s+(\d{1,2})\s+de\s+([A-Za-zÁÉÍÓÚáéíóú]+)\s+de\s+(\d{4})",
    re.IGNORECASE,
)

TITULO_RE = re.compile(r"\bT[ÍI]TULO\s+([A-ZÁÉÍÓÚ]+)\b\.?", re.IGNORECASE)
CAPITULO_RE = re.compile(r"\bCAP[ÍI]TULO\s+([IVXLCDM]+)\b\.?", re.IGNORECASE)
SECCION_RE = re.compile(r"\bSECCI[ÓO]N\s+([A-ZÁÉÍÓÚ]+)\b\.?", re.IGNORECASE)

# Cubre variantes reales observadas: "Artículo 1º .- " (con guion),
# "Artículo 1." (solo punto, sin guion), "ARTÍCULO 12." (mayúsculas).
# J-28 (2026-12-01): se tolera puntuación irregular entre "Artículo" y el
# número (hasta 2 caracteres de punto/espacio), porque así vienen impresos
# los encabezados en la fuente de la Ley de Cultura Cívica 2.9:
# "Artículo.47.-", "Artículo. 34.-", "Artículo73.-". Con la variante previa
# (espacio obligatorio) esos artículos no se detectaban y su texto quedaba
# pegado al artículo anterior con el metadato de éste (13 chunks del art. 47
# etiquetados como 46). El lookahead evita capturar el plural "artículos".
# El punto se exige como obligatorio a propósito -- sin esa condición, el
# patrón también capturaba referencias cruzadas dentro del propio texto
# (p. ej. "de conformidad con el artículo 11 de la Ley General...") y
# multiplicaba por 3 el número real de artículos.
#
# El guion NO se exige (a diferencia de una versión anterior de este
# script) porque varios documentos del corpus -- p. ej. la Ley de
# Responsabilidad Ambiental -- usan "Artículo 1." sin guion en absoluto.
# Como el guion ya no filtra nada, split_articles() aplica en su lugar una
# validación de secuencia ascendente (igual que split_fracciones()), para
# seguir descartando referencias cruzadas que por casualidad terminan en
# punto -- se encontró un caso real: "...fracción III del artículo 28
# BIS. Párrafo adicionado..." coincidía con el patrón y rompía la
# secuencia (31 -> 28 -> 32) antes de agregar este filtro.
ARTICULO_RE = re.compile(
    r"Art[íi]culo(?![A-Za-zÁÉÍÓÚáéíóú])[\s.]{0,2}(\d+)\s*(?:[°ºoO]|[Bb]is|[Tt]er)?\s*\.\s*-?\s*",
    re.IGNORECASE,
)

# J-28 (2026-12-01): encabezados con dígitos partidos por la extracción
# ("Artículo 9 0.", "Artículo 2 4 Ter."), verificados contra el PDF de la
# Ley de Desarrollo Urbano del DF 5.1, donde la fuente trae "Artículo 90."
# y "Artículo 24 Ter." limpios. Se repara el encabezado antes de
# split_articles(); el filtro de secuencia ascendente protege contra
# uniones equivocadas.
DIGITOS_PARTIDOS_ARTICULO_RE = re.compile(
    r"(Art[íi]culo\s+)(\d)\s+(\d)((?:\s*(?:[Bb]is|[Tt]er))?\s*\.\s*-?)",
    re.IGNORECASE,
)

# J-28 (2026-12-01): marcador de sección de transitorios. Sensible a
# mayúsculas a propósito: los encabezados reales van en mayúsculas
# ("TRANSITORIOS PRIMERO.", "TRANSITORIOS DEL DECRETO...", "TRANSITORIO DEL
# DECRETO..."), mientras que las citas internas en minúsculas o con solo la
# inicial mayúscula ("...; Transitorios Primero y Segundo del Decreto...",
# "artículos transitorios") no son secciones. El lookahead exige que le siga
# un ordinal o la palabra DECRETO, lo que descarta casos como "artículo
# TRANSITORIO TERCERO del decreto..." (Ley de Desarrollo Urbano).
TRANSITORIOS_MARK_RE = re.compile(
    r"\bTRANSITORIOS?\s*(?=(?i:DEL\s+DECRETO|DECRETO\b|PRIMERO\b|PRIMER\b|PRIMERA\b|ÚNICO\b|UNICO\b|ÚNICA\b|UNICA\b))"
)

FRACCION_RE = re.compile(r"(?:^|\s)([IVXLCDM]{1,6})\.\s*-?\s*")

ROMAN_VALUES = {"I": 1, "V": 5, "X": 10, "L": 50, "C": 100, "D": 500, "M": 1000}


def roman_to_int(value: str) -> int:
    total = 0
    for i, ch in enumerate(value):
        v = ROMAN_VALUES.get(ch, 0)
        if i + 1 < len(value) and v < ROMAN_VALUES.get(value[i + 1], 0):
            total -= v
        else:
            total += v
    return total


def _spanish_date_to_iso(dia: str, mes: str, anio: str) -> Optional[str]:
    mes_num = MESES.get(mes.strip().lower())
    if not mes_num:
        return None
    # J-28: la portada puede traer el día con un espacio partido por la
    # extracción ("EL 0 7 DE JUNIO"); se normaliza antes de convertir.
    dia_limpio = int(str(dia).replace(" ", ""))
    return f"{int(anio):04d}-{mes_num:02d}-{dia_limpio:02d}"


def _reparar_digitos_partidos(text: str) -> str:
    """J-28: une los dígitos partidos de encabezados tipo "Artículo 9 0."
    y "Artículo 2 4 Ter." (artefacto de extracción; el PDF trae los
    encabezados limpios)."""
    return DIGITOS_PARTIDOS_ARTICULO_RE.sub(
        lambda m: f"{m.group(1)}{m.group(2)}{m.group(3)}{m.group(4)}", text
    )


def _separar_transitorios(text: str):
    """J-28: separa la zona de transitorios (de la ley y de los decretos de
    reforma) del cuerpo de artículos. Devuelve (texto_articulos,
    texto_transitorios). El corte se hace en el PRIMER marcador de
    transitorios que aparece después del primer artículo, para no confundir
    menciones del preámbulo o del cuerpo temprano."""
    primer_articulo = ARTICULO_RE.search(text)
    if not primer_articulo:
        return text, ""
    corte = None
    for m in TRANSITORIOS_MARK_RE.finditer(text):
        if m.start() > primer_articulo.start():
            corte = m.start()
            break
    if corte is None:
        return text, ""
    return text[:corte], text[corte:]


@dataclass
class LegalChunk:
    chunk_id: str
    tipo_documento: str
    titulo_completo: str
    jurisdiccion: str
    fecha_publicacion: Optional[str]
    fecha_ultima_reforma: Optional[str]
    estado_vigencia: str
    titulo: Optional[str]
    capitulo: Optional[str]
    seccion: Optional[str]
    articulo: str
    fraccion: Optional[str]
    contexto_superior: str
    tema_principal: Optional[str]
    tipo_disposicion: Optional[str]
    sujetos_obligados: list
    cita_legal: str
    fuente: str
    texto: str
    needs_review: bool = field(default=False)


def clean_running_noise(text: str, titulo_completo: str) -> str:
    """Quita marcadores de página y el encabezado del documento que se
    repite en cada página (ruido típico de la extracción con PyPDF2).

    Corrección M1.1 (PPCU Hipódromo, diagnóstico de 2026): antes esta
    función colapsaba TODOS los espacios en uno (6,640 saltos de línea
    del PPCU -> 0). Eso destruyó la estructura de líneas del documento:
    a) strip_toc_block() no pudo detectar el índice (que en PPCU no usa
       puntos guía y solo se distingue por líneas), y b) números de
       tablas separados del texto siguiente por un salto de línea
       (p. ej. "Vivienda Plurifamiliar, 130, 29.90\nOficinas, ...")
       quedaron seguidos de una mayúscula, y SECCION_DECIMAL_RE los
       convirtió en falsos encabezados de sección (caso 29.90).
    Ahora se conservan los saltos de línea: se colapsan espacios y
    tabuladores dentro de cada línea, y se recortan espacios en los
    extremos, pero los párrafos y encabezados conservan su separación.
    """
    text = PAGE_MARKER_RE.sub(" ", text)
    header_pattern = re.compile(re.escape(titulo_completo.upper()))
    text = header_pattern.sub(" ", text)
    lineas = []
    for linea in text.splitlines():
        linea = re.sub(r"[ \t]+", " ", linea).strip()
        lineas.append(linea)
    return "\n".join(lineas).strip()


def extract_document_dates(raw_text: str):
    """J-28: ambas fechas se buscan SOLO en la portada (primeros 2,000
    caracteres). Buscar en todo el texto hacía que la fecha de publicación
    cayera en fechas de leyes abrogadas citadas en transitorios o en el
    cuerpo (Ley de Cultura Cívica: tomó el 29-dic-2017 de la ley abrogada;
    Ley de Desarrollo Urbano: habría tomado el 29-ene-1996). Si la portada
    no declara la fecha, se devuelve None en lugar de inferirla."""
    encabezado = raw_text[:2000]
    fecha_publicacion = None
    fecha_reforma = None
    m = PUBLICACION_RE.search(encabezado)
    if m:
        fecha_publicacion = _spanish_date_to_iso(*m.groups())
    m = REFORMA_RE.search(encabezado)
    if m:
        fecha_reforma = _spanish_date_to_iso(*m.groups())
    return fecha_publicacion, fecha_reforma


def split_by_hierarchy(text: str):
    """Recorre el texto y registra en qué posición cambia el Título,
    Capítulo o Sección vigente, para poder asignarlo luego a cada artículo."""
    markers = []
    for pattern, kind in ((TITULO_RE, "titulo"), (CAPITULO_RE, "capitulo"), (SECCION_RE, "seccion")):
        for m in pattern.finditer(text):
            markers.append((m.start(), kind, m.group(0).strip()))
    markers.sort(key=lambda item: item[0])
    return markers


def current_hierarchy_at(markers, position: int) -> dict:
    context = {"titulo": None, "capitulo": None, "seccion": None}
    for pos, kind, value in markers:
        if pos > position:
            break
        context[kind] = value
        if kind == "titulo":
            context["capitulo"] = None
            context["seccion"] = None
        elif kind == "capitulo":
            context["seccion"] = None
    return context


def split_articles(text: str):
    """Devuelve una lista de (numero_articulo, texto_articulo, posicion_inicial).

    Solo acepta un artículo si su número es mayor que el último aceptado
    (permite huecos -- artículos derogados, "Bis" no numerados -- pero no
    retrocesos), para filtrar referencias cruzadas que por casualidad
    terminan en punto y calzan con ARTICULO_RE."""
    raw_matches = list(ARTICULO_RE.finditer(text))
    matches = []
    last_num = 0
    for m in raw_matches:
        num = int(m.group(1))
        if not matches or num > last_num:
            matches.append(m)
            last_num = num
        # si no, se descarta como probable referencia cruzada: su texto
        # queda incluido dentro del artículo anterior, no genera un chunk
        # aparte.

    articles = []
    for i, m in enumerate(matches):
        start = m.end()
        end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        articles.append((m.group(1), text[start:end].strip(), m.start()))
    return articles


def split_fracciones(articulo_texto: str):
    """Divide un artículo en fracciones (I, II, III...). Solo acepta una
    fracción si continúa la secuencia ascendente esperada, para reducir
    falsos positivos al detectar números romanos sueltos en el texto."""
    matches = list(FRACCION_RE.finditer(articulo_texto))
    expected = 1
    accepted = []
    for m in matches:
        value = roman_to_int(m.group(1).upper())
        if value == expected:
            accepted.append(m)
            expected += 1
    if len(accepted) < 2:
        return [(None, articulo_texto)]
    # J-28 (2026-12-01): el texto entre el encabezado del artículo y su
    # primera fracción (el preámbulo: "Para los efectos de esta Ley, se
    # entenderá por:", "Son autoridades en materia de desarrollo urbano:",
    # o el cuerpo íntegro de artículos sin fracciones propias seguidos de
    # artículos con fracciones, como el art. 46 de la Ley de Cultura
    # Cívica) se perdía por completo. Se conserva adjunto a la primera
    # fracción, sin alterar el número de chunks ni sus identificadores.
    preambulo = articulo_texto[: accepted[0].start()].strip()
    fracciones = []
    for i, m in enumerate(accepted):
        start = m.end()
        end = accepted[i + 1].start() if i + 1 < len(accepted) else len(articulo_texto)
        texto_fraccion = articulo_texto[start:end].strip()
        if i == 0 and preambulo:
            texto_fraccion = f"{preambulo}\n{texto_fraccion}".strip()
        fracciones.append((m.group(1), texto_fraccion))
    return fracciones


def guess_tipo_disposicion(texto: str):
    """Heurística léxica simple, no un clasificador entrenado.
    Devuelve (tipo_candidato, necesita_revision)."""
    lowered = texto.lower()
    if re.search(r"\bqueda(n)?\s+prohibid", lowered) or "prohibición" in lowered:
        return "Prohibición", True
    if re.search(r"para\s+(los\s+)?efectos\s+de\s+(esta|la\s+presente)\s+ley", lowered):
        return "Definición", True
    if re.search(r"sanci[oó]n|multa|infracci[oó]n", lowered):
        return "Sanción", True
    if any(kw in lowered for kw in PROCEDURE_KEYWORDS):
        return "Procedimiento", True
    if re.search(r"deber(á|án)|estar(á|án)\s+obligad", lowered):
        return "Obligación", True
    return None, True


def guess_sujetos_obligados(texto: str, entidades_documento: list):
    encontrados = [nombre for nombre, _ in entidades_documento if nombre.lower() in texto.lower()]
    return encontrados[:5], bool(encontrados)


SECCION_DECIMAL_RE = re.compile(r"(\d+(?:\.\d+){1,4})\.?(?:\s*[-–—]\s*)?\s+(?=[A-ZÁÉÍÓÚ])")

# --- M1.1: estructuras de documentos multilínea (caso PPCU Hipódromo) ---
# Numerales romanos ordenados de más largo a más corto para evitar
# capturas parciales (VIII antes que V, etc.).
_NUMERALES_ROMANOS = ("X", "IX", "VIII", "VII", "VI", "V", "IV", "III", "II", "I")
# Marcador de índice ("ÍNDICE" / "INDICE") como línea propia.
INDICE_MARKER_RE = re.compile(r"^[ \t]*Í?NDICE[ \t]*$", re.IGNORECASE)
# Líneas decorativas de separación (reglas de "=" o "-").
DECORACION_RE = re.compile(r"^[ \t]*[=\-_–—]{2,}[ \t]*$")
# Encabezado de capítulo/estrategia en numeral romano, seguido de un
# título EN MAYÚSCULAS. Los ítems de lista ("II. La altura máxima
# permitida...", "I. Subprograma de restauración.") van en minúsculas y
# NO calzan: solo calzan los encabezados estructurales del documento
# (verificado en el PPCU: II. IMAGEN OBJETIVO, III. ESTRATEGIA DE
# DESARROLLO URBANO, ... VIII. ACCIONES ESTRATÉGICAS Y CORRESPONSABILIDAD
# SECTORIAL; los títulos de los ítems de lista nunca van en mayúsculas).
_ROMAN_HEADING_STR = (
    r"^[ \t]*(" + "|".join(_NUMERALES_ROMANOS) + r")[ \t]*\.?[ \t]+"
    r"([A-ZÁÉÍÓÚÜÑ][A-ZÁÉÍÓÚÜÑ \t\d.,;:()%\-–—]*)$"
)
ROMAN_HEADING_RE = re.compile(_ROMAN_HEADING_STR, re.MULTILINE)
# A partir de este número de líneas no vacías se asume un documento con
# estructura de líneas (PPCU: ~6.500 líneas vs PDDU-Cuauhtémoc: ~39 líneas,
# volcado de PyPDF2 prácticamente en un solo renglón). En documentos
# multilínea los encabezados reales van al inicio de línea; en documentos
# de flujo continuo el único camino posible es el original (correr el
# patrón sobre todo el texto una vez quitados los líderes de puntos).
UMBRAL_DOCUMENTO_MULTI_LINEA = 100


def _seccion_valida(numero: str) -> bool:
    """Filtro contra falsos positivos: medidas o cifras con forma decimal
    (p. ej. "000.00", producto de una cantidad en dinero) que casualmente
    calzan con el patrón de sección. No elimina todos los falsos positivos
    -- una cifra como "2.93" (probablemente una medida en m2) puede seguir
    colándose; es una limitación conocida de esta primera versión, no
    resuelta del todo."""
    partes = numero.split(".")
    if any(p.startswith("0") and len(p) > 1 for p in partes):
        return False
    if int(partes[0]) > 30:
        return False
    return True


def _en_inicio_de_linea(text: str, pos: int) -> bool:
    """M1.1: True si entre el inicio de la línea y `pos` solo hay espacios.

    Es el que separa encabezados reales (una línea propia, p. ej.
    "1.8. Usos del Suelo") de cifras y referencias numéricas dentro de
    párrafos o tablas (p. ej. "Vivienda Plurifamiliar, 130, 29.90"), y de
    los cruces de matriz del anexo (2.1, 6.1... a mitad de línea).
    """
    inicio = text.rfind("\n", 0, pos) + 1
    return not text[inicio:pos].strip()


def _titulo_desde_primer_linea(chunk_text: str) -> str:
    """Título de la sección: primera línea del fragmento, sin punto final."""
    primera = chunk_text.split("\n", 1)[0].strip()
    return primera.rstrip(".").strip() or primera


def _filtrar_secuencia_ascendente(matches, clave):
    """Filtro anti-referencia-cruzada compartido: solo acepta un número si
    su clave es mayor que la última aceptada. Se conserva sin cambios
    respecto a la versión anterior (el diagnóstico comprobó que, una vez
    quitado el índice y con encabezados al inicio de línea, la secuencia
    del cuerpo del PPCU es ascendente completa: 1.1...1.24.4, 3.1...3.14,
    4.1...4.4, 6.1...6.3, 7.1...7.3.3, 8.1...8.2; los reinicios entre
    capítulos (3.1 tras 1.24.4, 6.1 tras 4.4...) son ascendentes en
    comparación por tupla, y los cruces descendentes (1.1, 2.1, 6.1 de la
    matriz del anexo) siguen rechazándose)."""
    matches_aceptados = []
    ultima_clave = ()
    for m in matches:
        clave_actual = clave(m.group(1))
        if not matches_aceptados or clave_actual > ultima_clave:
            matches_aceptados.append(m)
            ultima_clave = clave_actual
    return matches_aceptados


def _split_sections_multilinea(text: str):
    """Camino M1.1 para documentos con estructura de líneas (PPCU).

    Solo se acepta como encabezado una coincidencia al inicio de línea
    (con espacios opcionales delante). El índice ya se retiró con
    strip_toc_block(), así que aquí no vuelve a aceptarse: si una entrada
    de índice sobreviviera, la regla de inicio de línea la deja en su
    línea, y el filtro ascendente evita aceptarla dos veces.
    """
    raw_matches = [
        m for m in SECCION_DECIMAL_RE.finditer(text)
        if _en_inicio_de_linea(text, m.start()) and _seccion_valida(m.group(1))
    ]

    def clave(numero: str):
        return tuple(int(p) for p in numero.split("."))

    matches = _filtrar_secuencia_ascendente(raw_matches, clave)

    sections = []
    for i, m in enumerate(matches):
        numero = m.group(1)
        start = m.end()
        end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        chunk_text = text[start:end].strip()
        titulo_seccion = _titulo_desde_primer_linea(chunk_text)
        sections.append((numero, titulo_seccion, chunk_text, m.start(), m.end()))
    return sections


def _split_sections_flujo(text: str):
    """Camino original (documento de flujo continuo, sin líneas útiles:
    PDDU Cuauhtémoc). Se conserva intacto el comportamiento previo a M1.1."""
    raw_matches = [m for m in SECCION_DECIMAL_RE.finditer(text) if _seccion_valida(m.group(1))]

    def clave(numero: str):
        return tuple(int(p) for p in numero.split("."))

    matches = _filtrar_secuencia_ascendente(raw_matches, clave)

    sections = []
    for i, m in enumerate(matches):
        numero = m.group(1)
        start = m.end()
        end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        chunk_text = text[start:end].strip()
        # El texto plano original (pre-M1.1) no tenía saltos de línea, así
        # que la extracción de título se hace sobre la versión colapsada,
        # para reproducir el comportamiento previo al pie de la letra.
        plano = " ".join(chunk_text.split())
        title_match = re.match(r"(.{5,100}?)(?:\.\s+[A-ZÁÉÍÓÚ]|$)", plano)
        titulo_seccion = title_match.group(1).strip() if title_match else chunk_text[:80]
        sections.append((numero, titulo_seccion, chunk_text, m.start(), m.end()))
    return sections


def split_sections_pddu(text: str):
    """Chunking para Programas de Desarrollo Urbano (PDDU/PPCU), que no usan
    'Artículo N.' sino secciones numeradas con decimales (4.1, 4.2, 4.3.1...).

    M1.1: el comportamiento ahora depende de la estructura del texto:

    - Documento multilínea (>= UMBRAL_DOCUMENTO_MULTI_LINEA líneas no
      vacías; caso PPCU Hipódromo): los encabezados reales van al inicio
      de su propia línea (p. ej. "1.8. Usos del Suelo"), así que solo se
      aceptan coincidencias al inicio de línea. Esto evita que cifras y
      referencias numéricas dentro de párrafos o tablas (29.90, 36.57,
      los cruces de la matriz del anexo...) se conviertan en encabezados.
    - Documento de flujo continuo (pocas líneas; caso PDDU Cuauhtémoc,
      volcado de PyPDF2 prácticamente en un renglón): se conserva el
      comportamiento original exacto.

    En ambos caminos se mantiene la regla de secuencia ascendente, que
    sigue filtrando referencias cruzadas y numeraciones incidentales.

    Devuelve una lista de (numero_seccion, titulo_seccion, texto, pos,
    fin_encabezado)."""
    lineas = [l for l in text.split("\n") if l.strip()]
    if len(lineas) >= UMBRAL_DOCUMENTO_MULTI_LINEA:
        return _split_sections_multilinea(text)
    return _split_sections_flujo(text)


def _indice_cuerpo_desde(lineas: list, desde: int):
    """M1.1: localiza el inicio del cuerpo del documento después del
    marcador ÍNDICE.

    Regla (verificada en el PPCU): el índice lista los capítulos romanos
    y el cuerpo los repite, con el mismo título. El cuerpo empieza en la
    PRIMERA repetición de un título de capítulo ya visto dentro del
    índice (los títulos se normalizan: mayúsculas, espacios colapsados,
    sin punto final). Se exige que esa línea repetida tenga encima una
    línea decorativa de reglas ("===="), marca del bloque de encabezado
    del cuerpo en el PPCU.
    Devuelve el índice de línea donde inicia la decoración del cuerpo, o
    None si no hay repetición (y entonces no se corta nada)."""
    vistos = set()
    norm = _normalizar_titulo_encabezado
    for i in range(desde + 1, len(lineas)):
        m = ROMAN_HEADING_RE.match(lineas[i])
        if not m:
            continue
        nombre = norm(m.group(2))
        decor_arriba = i > 0 and DECORACION_RE.match(lineas[i - 1]) is not None
        if decor_arriba and nombre in vistos:
            return i - 1
        vistos.add(nombre)
    return None


def _normalizar_titulo_encabezado(titulo: str) -> str:
    titulo = titulo.strip().upper().rstrip(".").strip()
    return re.sub(r"\s+", " ", titulo)


def strip_toc_block(text: str) -> str:
    """Quita el bloque de índice/tabla de contenidos, si lo hay. Se detecta
    por la concentración de "puntos guía" (p. ej. "4.4.1 Normas ...........71"),
    un patrón que no aparece en el cuerpo real del documento. Sin este paso,
    el índice generaba encabezados de sección duplicados que chocaban con el
    filtro de secuencia ascendente al llegar al cuerpo real -- se detectó
    con el PDDU de Cuauhtémoc, cuyo índice interno (48 líneas de puntos
    guía en un solo bloque) producía solo 2 fragmentos en vez de decenas.

    M1.1: el PPCU Hipódromo NO usa puntos guía, por lo que el método de los
    líderes de puntos no lo identificaba (0 coincidencias en el
    diagnóstico). Se agrega un segundo método para índices con estructura
    de líneas: si existe un marcador "ÍNDICE" y después de él se REPITE
    un título de capítulo romano ya listado en el índice (con línea
    decorativa encima), se elimina todo el bloque desde el marcador hasta
    el inicio del cuerpo. El índice del PPCU va desde el marcador
    "ÍNDICE" hasta la repetición de "I. FUNDAMENTACIÓN, MOTIVACIÓN Y
    DIAGNÓSTICO" en el cuerpo; localizado el bloque, se eliminan las
    entradas y con ellas la causa de que el filtro ascendente las
    aceptara antes que los encabezados reales del cuerpo."""
    resultado = text
    # 1) Método original: bloque delimitado por líneas de puntos guía.
    dot_leaders = list(re.finditer(r"\.{5,}\s*\d{1,4}", resultado))
    if len(dot_leaders) >= 5:
        inicio = dot_leaders[0].start()
        fin = dot_leaders[-1].end()
        resultado = resultado[:inicio] + " " + resultado[fin:]
    # 2) M1.1: índice con marcador y estructura de líneas, sin puntos guía.
    lineas = resultado.split("\n")
    idx_marker = None
    for i, linea in enumerate(lineas):
        if INDICE_MARKER_RE.match(linea):
            idx_marker = i
            break
    if idx_marker is not None:
        inicio_cuerpo = _indice_cuerpo_desde(lineas, idx_marker)
        if inicio_cuerpo is not None:
            resultado = "\n".join(lineas[:idx_marker] + lineas[inicio_cuerpo:])
    return resultado


def process_pddu_document(reviewed_path: str, titulo_completo: str, jurisdiccion: str,
                           fuente: str, tipo_documento: str):
    with open(reviewed_path, "r", encoding="utf-8") as f:
        raw_text = f.read()
    text = clean_running_noise(raw_text, titulo_completo)
    text = strip_toc_block(text)
    sections = split_sections_pddu(text)

    es_multi = (
        len([l for l in text.split("\n") if l.strip()]) >= UMBRAL_DOCUMENTO_MULTI_LINEA
    )

    chunks = []
    if not es_multi:
        # Camino original (PDDU Cuauhtémoc): solo secciones decimales,
        # con el filtro de longitud previo a M1.1.
        for numero, titulo_seccion, texto, _pos, _fin in sections:
            if len(texto) < 15:
                continue
            capitulo = numero.split(".")[0]
            chunk = LegalChunk(
                chunk_id=hashlib.sha1(f"{titulo_completo}-{numero}".encode()).hexdigest()[:12],
                tipo_documento=tipo_documento,
                titulo_completo=titulo_completo,
                jurisdiccion=jurisdiccion,
                fecha_publicacion=None,
                fecha_ultima_reforma=None,
                estado_vigencia="Vigente",
                titulo=f"Capítulo {capitulo}",
                capitulo=None,
                seccion=numero,
                articulo=numero,
                fraccion=None,
                contexto_superior=titulo_seccion,
                tema_principal=titulo_seccion,
                tipo_disposicion=None,
                sujetos_obligados=[],
                cita_legal=f"{titulo_completo}, Sección {numero} ({titulo_seccion})",
                fuente=fuente,
                texto=texto,
                needs_review=True,
            )
            chunks.append(chunk)
        return [asdict(c) for c in chunks]

    # Camino M1.1 (PPCU Hipódromo): fusiona capítulos romanos (II. IMAGEN
    # OBJETIVO, V. ESTRATEGIA ECONÓMICA...) con secciones decimales en una
    # única lista de límites ordenados por posición. Cada chunk cubre el
    # texto desde el fin de su encabezado hasta el inicio del límite
    # siguiente, de modo que no se pierde contenido entre límites
    # consecutivos. El texto de los encabezados romanos se conserva dentro
    # del texto de su chunk; para los decimales, el encabezado ya venía
    # incluido desde la versión anterior (el título inicia el texto).
    limites = []
    for m in ROMAN_HEADING_RE.finditer(text):
        limites.append({
            "pos": m.start(),
            "fin": m.end(),
            "tipo": "capitulo",
            "numero": m.group(1),
            "titulo": m.group(2).strip(),
        })
    for numero, titulo_seccion, _texto, pos, fin in sections:
        limites.append({
            "pos": pos,
            "fin": fin,
            "tipo": "seccion",
            "numero": numero,
            "titulo": titulo_seccion,
        })
    limites.sort(key=lambda b: b["pos"])

    capitulo_num = None
    capitulo_titulo = None
    for i, lim in enumerate(limites):
        siguiente = limites[i + 1]["pos"] if i + 1 < len(limites) else len(text)
        if lim["tipo"] == "capitulo":
            capitulo_num = lim["numero"]
            capitulo_titulo = lim["titulo"]
            # El encabezado romano queda dentro del texto de su chunk.
            texto = text[lim["pos"]:siguiente].strip()
            chunk = LegalChunk(
                chunk_id=hashlib.sha1(f"{titulo_completo}-{lim['numero']}".encode()).hexdigest()[:12],
                tipo_documento=tipo_documento,
                titulo_completo=titulo_completo,
                jurisdiccion=jurisdiccion,
                fecha_publicacion=None,
                fecha_ultima_reforma=None,
                estado_vigencia="Vigente",
                titulo=f"Capítulo {lim['numero']}",
                capitulo=None,
                seccion=lim["numero"],
                articulo=lim["numero"],
                fraccion=None,
                contexto_superior=lim["titulo"],
                tema_principal=lim["titulo"],
                tipo_disposicion=None,
                sujetos_obligados=[],
                cita_legal=f"{titulo_completo}, Capítulo {lim['numero']} ({lim['titulo']})",
                fuente=fuente,
                texto=texto,
                needs_review=True,
            )
            chunks.append(chunk)
        else:
            numero = lim["numero"]
            titulo_seccion = lim["titulo"]
            texto = text[lim["fin"]:siguiente].strip()
            cita = (f"{titulo_completo}, Cap. {capitulo_num}, "
                    f"Sección {numero} ({titulo_seccion})" if capitulo_num
                    else f"{titulo_completo}, Sección {numero} ({titulo_seccion})")
            chunk = LegalChunk(
                chunk_id=hashlib.sha1(f"{titulo_completo}-{numero}".encode()).hexdigest()[:12],
                tipo_documento=tipo_documento,
                titulo_completo=titulo_completo,
                jurisdiccion=jurisdiccion,
                fecha_publicacion=None,
                fecha_ultima_reforma=None,
                estado_vigencia="Vigente",
                titulo=f"Capítulo {capitulo_num}" if capitulo_num else f"Capítulo {numero.split('.')[0]}",
                capitulo=f"{capitulo_num}. {capitulo_titulo}" if capitulo_num else None,
                seccion=numero,
                articulo=numero,
                fraccion=None,
                contexto_superior=titulo_seccion,
                tema_principal=titulo_seccion,
                tipo_disposicion=None,
                sujetos_obligados=[],
                cita_legal=cita,
                fuente=fuente,
                texto=texto,
                needs_review=True,
            )
            chunks.append(chunk)
    return [asdict(c) for c in chunks]


def process_document(reviewed_path: str, titulo_completo: str, jurisdiccion: str,
                      fuente: str, tipo_documento: str = "Ley"):
    if tipo_documento == "Programa de Desarrollo Urbano":
        return process_pddu_document(reviewed_path, titulo_completo, jurisdiccion, fuente, tipo_documento)

    with open(reviewed_path, "r", encoding="utf-8") as f:
        raw_text = f.read()

    fecha_publicacion, fecha_reforma = extract_document_dates(raw_text)
    text = clean_running_noise(raw_text, titulo_completo)
    text = _reparar_digitos_partidos(text)

    entidades_documento = []
    if _NER_AVAILABLE:
        try:
            nlp = load_spanish_model()
            entidades_documento = extract_actor_entities(text, nlp)
        except Exception as error:  # pragma: no cover
            print(f"[aviso] No se pudo ejecutar NER de autoridades: {error}")
    else:
        print("[aviso] spaCy/es_core_news_sm no disponible: sujetos_obligados quedará vacío.")

    hierarchy_markers = split_by_hierarchy(text)

    # J-28 (2026-12-01): los transitorios de la ley y de sus decretos de
    # reforma quedaban pegados al último artículo (el texto del último
    # artículo corría hasta el fin del documento), concentrando decenas de
    # miles de caracteres en un solo chunk con el metadato de ese artículo.
    # Se separan y se les generan chunks propios, uno por bloque
    # (transitorios de la ley, transitorios de cada decreto).
    articulos_texto, transitorios_texto = _separar_transitorios(text)
    articles = split_articles(articulos_texto)

    chunks = []
    for articulo_num, articulo_texto, pos in articles:
        contexto = current_hierarchy_at(hierarchy_markers, pos)
        contexto_superior = " / ".join(
            v for v in (contexto["titulo"], contexto["capitulo"], contexto["seccion"]) if v
        ) or titulo_completo

        for fraccion_num, fraccion_texto in split_fracciones(articulo_texto):
            if not fraccion_texto or len(fraccion_texto) < 10:
                continue
            tipo_disposicion, tipo_needs_review = guess_tipo_disposicion(fraccion_texto)
            sujetos, sujetos_found = guess_sujetos_obligados(fraccion_texto, entidades_documento)

            cita = f"{titulo_completo}, Art. {articulo_num}"
            if fraccion_num:
                cita += f", Fracc. {fraccion_num}"

            chunk = LegalChunk(
                chunk_id=hashlib.sha1(f"{titulo_completo}-{articulo_num}-{fraccion_num}".encode()).hexdigest()[:12],
                tipo_documento=tipo_documento,
                titulo_completo=titulo_completo,
                jurisdiccion=jurisdiccion,
                fecha_publicacion=fecha_publicacion,
                fecha_ultima_reforma=fecha_reforma,
                estado_vigencia="Vigente",
                titulo=contexto["titulo"],
                capitulo=contexto["capitulo"],
                seccion=contexto["seccion"],
                articulo=articulo_num,
                fraccion=fraccion_num,
                contexto_superior=contexto_superior,
                tema_principal=None,
                tipo_disposicion=tipo_disposicion,
                sujetos_obligados=sujetos,
                cita_legal=cita,
                fuente=fuente,
                texto=fraccion_texto,
                needs_review=(tipo_needs_review or not sujetos_found or tipo_disposicion is None),
            )
            chunks.append(chunk)

    # J-28: chunks de transitorios, uno por bloque (ley / cada decreto).
    if transitorios_texto:
        marcas = list(TRANSITORIOS_MARK_RE.finditer(transitorios_texto))
        contexto = current_hierarchy_at(hierarchy_markers, len(articulos_texto))
        for idx, m in enumerate(marcas):
            end = marcas[idx + 1].start() if idx + 1 < len(marcas) else len(transitorios_texto)
            texto_bloque = transitorios_texto[m.start():end].strip()
            if len(texto_bloque) < 10:
                continue
            chunks.append(
                {
                    "chunk_id": hashlib.sha1(
                        f"{titulo_completo}-transitorios-{idx}".encode()
                    ).hexdigest()[:12],
                    "tipo_documento": tipo_documento,
                    "titulo_completo": titulo_completo,
                    "jurisdiccion": jurisdiccion,
                    "fecha_publicacion": fecha_publicacion,
                    "fecha_ultima_reforma": fecha_reforma,
                    "estado_vigencia": "Vigente",
                    "titulo": contexto["titulo"],
                    "capitulo": contexto["capitulo"],
                    "seccion": contexto["seccion"],
                    "articulo": None,
                    "fraccion": None,
                    "contexto_superior": "Transitorios",
                    "tema_principal": "Transitorios",
                    "tipo_disposicion": None,
                    "sujetos_obligados": [],
                    "cita_legal": f"{titulo_completo}, Transitorios",
                    "fuente": fuente,
                    "texto": texto_bloque,
                    "needs_review": True,
                }
            )

    return [asdict(c) if isinstance(c, LegalChunk) else c for c in chunks]


def main():
    parser = argparse.ArgumentParser(
        description="Procesa una ley ya revisada (*_reviewed.txt) en fragmentos con metadatos."
    )
    parser.add_argument("reviewed_path", nargs="?", help="Ruta al archivo *_reviewed.txt")
    parser.add_argument("--titulo", help="Título completo del documento")
    parser.add_argument("--jurisdiccion", default="Ciudad de México")
    parser.add_argument("--fuente", help="URL o referencia oficial del documento")
    parser.add_argument("--tipo-documento", default="Ley")
    parser.add_argument("--out", help="Ruta de salida JSON (por defecto, junto al archivo de entrada)")
    parser.add_argument(
        "--batch",
        metavar="CONFIG_JSON",
        help=(
            "Ruta a un JSON con la lista de documentos a procesar, en vez de pasar "
            "un solo archivo. Cada entrada: {'reviewed_path', 'titulo', 'fuente', "
            "'jurisdiccion' (opcional), 'tipo_documento' (opcional)}. "
            "Los documentos cuyo reviewed_path todavía no exista se saltan con un aviso, "
            "para que puedas correr el mismo comando conforme vayas terminando la revisión de OCR."
        ),
    )
    args = parser.parse_args()

    if args.batch:
        with open(args.batch, "r", encoding="utf-8") as f:
            entries = json.load(f)
        procesados, saltados = 0, 0
        for entry in entries:
            reviewed_path = entry["reviewed_path"]
            if not os.path.exists(reviewed_path):
                print(f"[saltado] Aún no existe: {reviewed_path} (falta terminar la revisión de OCR)")
                saltados += 1
                continue
            chunks = process_document(
                reviewed_path,
                entry["titulo"],
                entry.get("jurisdiccion", "Ciudad de México"),
                entry["fuente"],
                entry.get("tipo_documento", "Ley"),
            )
            out_path = entry.get("out") or os.path.splitext(reviewed_path)[0] + "_chunks.json"
            with open(out_path, "w", encoding="utf-8") as f_out:
                json.dump(chunks, f_out, ensure_ascii=False, indent=2)
            necesitan_revision = sum(1 for c in chunks if c["needs_review"])
            print(f"[ok] {entry['titulo']}: {len(chunks)} fragmentos ({necesitan_revision} para revisión) -> {out_path}")
            procesados += 1
        print(f"\nResumen: {procesados} documentos procesados, {saltados} pendientes de revisión de OCR.")
        return

    if not args.reviewed_path or not args.titulo or not args.fuente:
        parser.error("sin --batch, se requieren: reviewed_path, --titulo y --fuente")

    chunks = process_document(
        args.reviewed_path, args.titulo, args.jurisdiccion, args.fuente, args.tipo_documento
    )

    out_path = args.out or os.path.splitext(args.reviewed_path)[0] + "_chunks.json"
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(chunks, f, ensure_ascii=False, indent=2)

    necesitan_revision = sum(1 for c in chunks if c["needs_review"])
    print(f"Documento procesado: {len(chunks)} fragmentos generados.")
    print(f"  -> {necesitan_revision} requieren revisión manual (tipo_disposicion o sujetos_obligados).")
    print(f"Guardado en: {out_path}")


if __name__ == "__main__":
    main()
