#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Pruebas de la corrección M1.1 del parser PDDU/PPCU en
legal_document_processor.py.

Requisitos verificados (orden del kit M1.1):
 1. Las entradas del índice no se convierten en chunks.
 2. Los encabezados reales del cuerpo sí se conservan.
 3. Secciones decimales 1.8, 1.14, 3.4.1, 3.6, 3.10, 4.2, 4.4 con
    identificador y título correctos.
 4. El contenido de cada sección procede del cuerpo, no del índice.
 5. 4.4 conserva su contenido real.
 6. V. ESTRATEGIA ECONÓMICA y VI. ACCIONES ESTRATÉGICAS son reconocidas.
 7. 29.90 no produce un falso encabezado.
 8. No se fusionan secciones independientes.
 9. No se pierde contenido entre límites consecutivos.
10. La limpieza conserva los saltos de línea necesarios.
11. La corrección no rompe el procesamiento de los otros documentos.

Uso:
    python3 tests/test_parser_ppcu_correccion.py
(o: python3 -m unittest tests.test_parser_ppcu_correccion)
"""

import json
import os
import re
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import legal_document_processor as ldp  # noqa: E402

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PPCU_TXT = os.path.join(REPO_ROOT, "leyes_cdmx", "PPCU_Hipodromo_reviewed.txt")
TITULO_PPCU = "Programa Parcial de Desarrollo Urbano Hipódromo"

# Conteos estructurales de línea base (capturados en memoria ANTES de la
# corrección M1.1, /tmp/baseline_pre_fix.py). Sirven como prueba de
# regresión de los otros documentos (requisito 11).
CONTEO_BASELINE = {
    "LEY_AMBIENTAL_DE_LA_CDMX_1.2_reviewed.txt": 988,
    "LEY_DE_DESARROLLO_URBANO_DEL_DF_5.1_reviewed.txt": 418,
    "LEY_DE_ESTABLECIMIENTOS_MERCANTILES_PARA_LA_CDMX_5.4_reviewed.txt": 343,
    "LEY_DE_RESPONSABILIDAD_AMBIENTAL_DE_LA_CDMX_1_reviewed.txt": 180,
    "LEY_ORGANICA_DE_ALCALDIAS_DE_LA_CDMX_6.4_reviewed.txt": 600,
    "LEY_ORGANICA_DE_LA_PAOT_DE_LA_CDMX_3_2_reviewed.txt": 202,
    "REGLAMENTO_DE_LA_LEY_AMBIENTAL_DE_LA_CIUDAD_DE_MEXICO_1_1_reviewed.txt": 100,
    "REGLAMENTO_DE_LA_LEY_DE_CULTURA_CIVICA_DE_LA_CDMX_1_reviewed.txt": 460,
    "REGLAMENTO_DE_LA_LEY_DE_ESTABLECIMIENTOS_MERCANTILES_PARA_LA_CIUDAD_DE_MEXICO_1_reviewed.txt": 194,
    "RGTO_DE_CONSTRUCCIONES_DEL_DISTRITO_FEDERAL_8_1_reviewed.txt": 552,
    "RGTO_DE_LA_LEY_DE_DESA_URBANO_DEL_DF_4_2_reviewed.txt": 502,
    "RGTO_IMPACTO_AMB_Y_RIESGO_ CDMX_1_1_reviewed.txt": 535,
    "REGLAMENTO_LEY_AMBIENTAL_CDMX_AUTORREGULACION_Y_AUDITORIAS_AMBIENTALES_1_reviewed.txt": 457,
    "REGLAMENTO_PARA_EL_ORDENAMIENTO_DEL_PAISAJE_URBANO_DEL_DF_1_reviewed.txt": 307,
    "REGTO_DE_VERIFICACION_ADMIN_DF4_reviewed.txt": 320,
    "RGTO_LEY_AMB_CDMX_EN_MATERIA_DE_MANIFESTACION_AMBIENTAL_UNICA_1_1_reviewed.txt": 190,
    "RGTO_LEY_ORG_PAOT_2_reviewed.txt": 490,
}

# Secciones decimal esperadas del PPCU (encabezados reales del cuerpo,
# verificados línea a línea en el archivo fuente).
DECIMALES_ESPERADOS_PPCU = (
    ["1.1", "1.2", "1.3", "1.4", "1.5", "1.5.1", "1.5.2", "1.6",
     "1.6.1", "1.6.2", "1.6.3", "1.7", "1.8", "1.9", "1.10", "1.11",
     "1.12", "1.13", "1.14", "1.15", "1.16", "1.17", "1.18", "1.19",
     "1.20", "1.21", "1.22", "1.22.1", "1.22.2", "1.23", "1.24",
     "1.24.1", "1.24.2", "1.24.3", "1.24.4"]
    + ["3.1", "3.2", "3.3", "3.4", "3.4.1", "3.5", "3.6", "3.7", "3.8",
       "3.9", "3.10", "3.11", "3.12", "3.13", "3.14"]
    + ["4.1", "4.2", "4.3", "4.3.1", "4.3.2", "4.3.3", "4.4"]
    + ["6.1", "6.2", "6.3"]
    + ["7.1", "7.2", "7.3", "7.3.1", "7.3.2", "7.3.3"]
    + ["8.1", "8.2"]
)
ROMANOS_ESPERADOS_PPCU = ["I", "II", "III", "IV", "V", "VI", "VII", "VIII"]

TITULOS_ESPERADOS = {
    "1.8": "Usos del Suelo",
    "1.14": "Vivienda",
    "3.4.1": "Usos del Suelo",
    "3.6": "Transporte",
    "3.10": "Vivienda",
    "4.2": "Zonificación",
    "4.4": "Polígonos de Actuación",
    "V": "ESTRATEGIA ECONÓMICA",
    "VI": "ACCIONES ESTRATÉGICAS",
}


def chunks_ppcu():
    return ldp.process_document(
        PPCU_TXT, TITULO_PPCU, "Ciudad de México",
        "PENDIENTE: URL de la Gaceta Oficial",
        tipo_documento="Programa de Desarrollo Urbano",
    )


class PruebasIndiceSinPuntosGuia(unittest.TestCase):
    """Unidad: strip_toc_block corta índices SIN líderes de puntos (req. 1)."""

    def test_corta_indice_y_conserva_cuerpo(self):
        texto = "\n".join([
            "Portada del documento",
            "ÍNDICE",
            "================================================================================",
            "I. FUNDAMENTACIÓN, MOTIVACIÓN Y DIAGNÓSTICO.",
            "   1.1 Fundamentación Jurídica",
            "   1.2 Definición del Área de Estudio",
            "   1.8 Usos del Suelo",
            "II. IMAGEN OBJETIVO.",
            "IV. ORDENAMIENTO TERRITORIAL.",
            "   4.2 Zonificación",
            "   4.4 Polígonos de Actuación",
            "================================================================================",
            "I. FUNDAMENTACIÓN, MOTIVACIÓN Y DIAGNÓSTICO",
            "================================================================================",
            "",
            "Cuerpo real del documento con contenido jurídico suficiente.",
        ])
        salida = ldp.strip_toc_block(texto)
        self.assertNotIn("ÍNDICE", salida)
        self.assertNotIn("   1.8 Usos del Suelo", salida)
        self.assertNotIn("I. FUNDAMENTACIÓN, MOTIVACIÓN Y DIAGNÓSTICO.\n   1.1", salida)
        self.assertIn("Cuerpo real del documento", salida)
        # La decoración y el encabezado del cuerpo se conservan.
        self.assertIn("I. FUNDAMENTACIÓN, MOTIVACIÓN Y DIAGNÓSTICO\n====", salida)

    def test_indice_sin_repeticion_no_corta_nada(self):
        # Si el cuerpo no repite ningún título del índice, no se corta
        # (protección contra falsos positivos).
        texto = "\n".join([
            "ÍNDICE",
            "I. CAPÍTULO ÚNICO.",
            "   1.1 Sección A",
            "=====",
            "Texto introductorio sin repetir títulos.",
        ])
        self.assertEqual(ldp.strip_toc_block(texto), texto)

    def test_lideres_de_puntos_siguen_quitando_indice(self):
        # Regresión del método original (PDDU Cuauhtémoc usa puntos guía).
        texto = ("DECRETO PRIMERO\nÍNDICE\n1.1 Antecedentes.........3\n"
                 "1.2 Diagnóstico........14\n1.2.1 Relación.......14\n"
                 "1.2.2 Aspectos.........14\n1.2.3 Usos............21\n"
                 "CUERPO. CONTENIDO REAL DEL DOCUMENTO")
        salida = ldp.strip_toc_block(texto)
        self.assertNotIn(".........3", salida)
        self.assertIn("CUERPO. CONTENIDO REAL", salida)


class PruebasEncabezadosLinea(unittest.TestCase):
    """Unidad: split_sections en modo multilínea (req. 2, 3, 7, 8)."""

    def test_encabezado_al_inicio_de_linea_con_punto(self):
        texto = ("1.8. Usos del Suelo\nContenido del apartado 1.8 "
                 "con longitud suficiente.\n")
        secciones = ldp._split_sections_multilinea(texto)
        self.assertEqual([s[0] for s in secciones], ["1.8"])
        self.assertEqual(secciones[0][1], "Usos del Suelo")
        self.assertIn("Contenido del apartado 1.8", secciones[0][2])

    def test_variante_con_guion_tres_punto_uno(self):
        texto = ("III. ESTRATEGIA DE DESARROLLO URBANO.\n\n"
                 "3.1.- Estrategia de Integración al Ámbito Metropolitano.\n"
                 "Contenido de la estrategia metropolitana.\n")
        secciones = ldp._split_sections_multilinea(texto)
        self.assertEqual([s[0] for s in secciones], ["3.1"])
        self.assertEqual(secciones[0][1],
                         "Estrategia de Integración al Ámbito Metropolitano")

    def test_cifra_de_tabla_no_es_encabezado(self):
        texto = ("tabla de datos\n"
                 "Vivienda Plurifamiliar, 130, 29.90\n"
                 "Oficinas, 69, 15.87\n"
                 "Vivienda Unifamiliar, 159, 36.57\n")
        secciones = ldp._split_sections_multilinea(texto)
        self.assertEqual(secciones, [])

    def test_referencia_cruzada_descendente_se_rechaza(self):
        texto = ("7.1. Administración Urbana\n"
                 "Contenido de administración urbana.\n"
                 "4.2 Zonificación\n"
                 "Señalado anteriormente en la sección dezonificación.\n")
        secciones = ldp._split_sections_multilinea(texto)
        self.assertEqual([s[0] for s in secciones],
                         ["7.1"],
                         "la mención descendente 4.2 no debe abrir sección")

    def test_reinicio_ascendente_por_capitulo_se_acepta(self):
        texto = ("IV. ORDENAMIENTO TERRITORIAL\n"
                 "4.4. Polígonos de Actuación\n"
                 "Texto de polígonos.\n"
                 "VI. ACCIONES ESTRATÉGICAS\n"
                 "6.1. Programas de Desarrollo Urbano\n"
                 "Texto de programas.\n")
        secciones = ldp._split_sections_multilinea(texto)
        self.assertEqual([s[0] for s in secciones], ["4.4", "6.1"])


class PruebasRomanos(unittest.TestCase):
    """Unidad: encabezados romanos estructurales vs ítems de lista."""

    def test_encabezados_estructurales_reconocidos(self):
        casos = [
            "I. FUNDAMENTACIÓN, MOTIVACIÓN Y DIAGNÓSTICO",
            "II. IMAGEN OBJETIVO",
            "III. ESTRATEGIA DE DESARROLLO URBANO.",
            "IV. ORDENAMIENTO TERRITORIAL",
            "V. ESTRATEGIA ECONÓMICA",
            "VI. ACCIONES ESTRATÉGICAS",
            "VII. ESTRATEGIA DE GESTIÓN DEL DESARROLLO URBANO",
            "VIII. ACCIONES ESTRATÉGICAS Y CORRESPONSABILIDAD SECTORIAL",
            " VII. ESTRATEGIA DE GESTIÓN DEL DESARROLLO URBANO",
        ]
        for linea in casos:
            m = ldp.ROMAN_HEADING_RE.match(linea)
            self.assertIsNotNone(m, f"debe reconocer: {linea!r}")
            self.assertIn(m.group(2).strip(), linea)

    def test_items_de_lista_no_son_capitulos(self):
        # Los ítems de lista romanos (con título en minúsculas) NO son
        # capítulos estructurales.
        casos = [
            "I. Subprograma de restauración.",
            "II. La altura máxima permitida para las edificaciones es de 15 metros,",
            "II. Subprograma de Manejo de Reciclaje de Agua.",
            "VI. Subprograma de separación de basura y recolección de sus",
            "V. Subprograma de Reciclaje.",
            "IX. Subprograma de Mejoramiento de Imagen del Parque México.",
        ]
        for linea in casos:
            self.assertIsNone(ldp.ROMAN_HEADING_RE.match(linea),
                              f"{linea!r} no debe reconocerse como capítulo romano")


class PruebasLimpieza(unittest.TestCase):
    """Unidad req. 10: clean_running_noise conserva saltos de línea."""

    def test_conserva_saltos_y_quita_ruido(self):
        texto = ("---PAGE 2---\nPROGRAMA PARCIAL DE DESARROLLO URBANO HIPÓDROMO\n"
                 "Primer párrafo.\n\n\nSegundo   párrafo con    espacios.\n")
        salida = ldp.clean_running_noise(
            texto, "Programa Parcial de Desarrollo Urbano Hipódromo")
        self.assertIn("Primer párrafo.\n\n", salida)
        self.assertIn("Segundo párrafo con espacios.", salida)
        self.assertNotIn("PAGE", salida)
        # El encabezado repetido de página se elimina (misma conducta que
        # antes de la corrección; es sensible a mayúsculas).
        self.assertNotIn("PROGRAMA PARCIAL", salida)
        self.assertNotIn("Programa Parcial de Desarrollo Urbano Hipódromo", salida)
        self.assertGreater(salida.count("\n"), 0)


class PruebasIntegracionPPCUReal(unittest.TestCase):
    """Integración contra el archivo real (req. 3-9)."""

    @classmethod
    def setUpClass(cls):
        cls.chunks = chunks_ppcu()
        cls.por_seccion = {c["seccion"]: c for c in cls.chunks}
        cls.secciones = [c["seccion"] for c in cls.chunks]

    def test_cantidad_y_orden(self):
        # 68 secciones decimales + 8 capítulos romanos, sin duplicados.
        self.assertEqual(len(self.chunks), 76)
        self.assertEqual(len(set(self.secciones)), 76)

    def test_secciones_decimales_completas_y_en_orden(self):
        decimales = [s for s in self.secciones if "." in s]
        self.assertEqual(decimales, DECIMALES_ESPERADOS_PPCU)

    def test_capitulos_romanos_reconocidos(self):
        for rom in ROMANOS_ESPERADOS_PPCU:
            self.assertIn(rom, self.por_seccion, f"falta capítulo {rom}")
            chunk = self.por_seccion[rom]
            self.assertEqual(chunk["titulo"], f"Capítulo {rom}")
            self.assertTrue(chunk["cita_legal"].startswith(TITULO_PPCU))
            # el texto del encabezado romano se conserva
            self.assertIn(chunk["contexto_superior"].split()[0],
                          chunk["texto"])

    def test_v_y_vi_con_titulo_correcto(self):
        self.assertEqual(self.por_seccion["V"]["contexto_superior"],
                         "ESTRATEGIA ECONÓMICA")
        self.assertEqual(self.por_seccion["VI"]["contexto_superior"],
                         "ACCIONES ESTRATÉGICAS")
        self.assertIn("V. ESTRATEGIA ECONÓMICA", self.por_seccion["V"]["texto"])
        self.assertIn("VI. ACCIONES ESTRATÉGICAS", self.por_seccion["VI"]["texto"])

    def test_objetivos_con_titulo_correcto(self):
        # Título del encabezado, tal como está en la línea del cuerpo.
        for numero, titulo in TITULOS_ESPERADOS.items():
            self.assertIn(numero, self.por_seccion, f"falta {numero}")
            c = self.por_seccion[numero]
            if numero in ("V", "VI"):
                self.assertEqual(c["contexto_superior"], titulo)
            else:
                self.assertEqual(c["contexto_superior"], titulo,
                                 f"{numero}: titulo obtenido {c['contexto_superior']!r}")
        # Capítulo romano correcto para los decimales.
        capitulo_por_prefixo = {"1": "I", "3": "III", "4": "IV",
                                "6": "VI", "7": "VII", "8": "VIII"}
        for numero in TITULOS_ESPERADOS:
            if "." not in numero:
                continue
            esperado = capitulo_por_prefixo[numero.split(".")[0]]
            self.assertEqual(self.por_seccion[numero]["capitulo"].split(".")[0],
                             esperado,
                             f"{numero} con capitulo Romano equivocado")

    def test_contenido_desde_cuerpo_no_indice(self):
        # El contenido de las secciones objetivo viene del cuerpo.
        self.assertIn("Para el análisis del uso del suelo se recolectó",
                      self.por_seccion["1.8"]["texto"])
        self.assertIn("159,400 viviendas",
                      self.por_seccion["1.14"]["texto"])
        self.assertIn("La zonificación es la siguiente",
                      self.por_seccion["4.2"]["texto"])
        # El cuerpo de 1.8 largo y real (10k+), no el título del índice.
        self.assertGreater(len(self.por_seccion["1.8"]["texto"]), 5000)
        # Ningún chunk es un fragmento del índice: el fragmento contaminado
        # del bug anterior ya no existe.
        for c in self.chunks:
            self.assertFalse(
                c["texto"].startswith("Polígonos de Actuación V. ESTRATEGIA"),
                "el chunk 4.4 del bug (texto de índice) reapareció")

    def test_4_4_conserva_contenido_real(self):
        texto = self.por_seccion["4.4"]["texto"]
        self.assertIn("Polígonos de Actuación", texto)
        self.assertIn("no se consideran polígonos de actuación", texto)

    def test_29_90_no_es_encabezado_y_no_se_pierde(self):
        self.assertNotIn("29.90", self.por_seccion)
        con_2990 = [c for c in self.chunks if "29.90" in c["texto"]]
        self.assertTrue(con_2990, "la cifra 29.90 debe seguir presente en el corpus")
        self.assertTrue(all("29.90" not in c["cita_legal"] for c in self.chunks))

    def test_no_fusion_indevida(self):
        # Secciones independientes no comparten texto de la otra: p. ej.
        # el texto de 4.2 no contiene el inicio de 4.4, y 6.3 no contiene
        # el encabezado del capítulo VII.
        self.assertNotIn("no se consideran polígonos de actuación",
                         self.por_seccion["4.2"]["texto"])
        self.assertNotIn("VII. ESTRATEGIA DE GESTIÓN",
                         self.por_seccion["6.3"]["texto"])

    def test_sin_perdidas_entre_limites(self):
        # Recalcula los límites con las funciones públicas y comprueba que
        # la unión de [fin_i, pos_{i+1}) cubre el cuerpo sin huecos.
        with open(PPCU_TXT, encoding="utf-8") as f:
            texto = ldp.strip_toc_block(ldp.clean_running_noise(
                f.read(), TITULO_PPCU))
        limites = [(m.start(), m.end()) for m in ldp.ROMAN_HEADING_RE.finditer(texto)]
        limites += [(pos, fin) for _n, _t, _x, pos, fin in
                    ldp.split_sections_pddu(texto)]
        limites.sort()
        for i in range(len(limites) - 1):
            self.assertLessEqual(limites[i][1], limites[i + 1][0],
                                 f"solape entre límites {i} y {i+1}")
            texto_entre = texto[limites[i][1]:limites[i + 1][0]]
            # todo texto entre límites queda dentro de alguno de los chunks
            contenido = texto_entre.strip()
            if contenido and self._sin_deco(contenido):
                self.assertTrue(
                    any(contenido[:80] in c["texto"] or
                        c["texto"] in texto[limites[i][1]:limites[i + 1][0]]
                        for c in self.chunks),
                    f"contenido entre límites {i}->{i+1} se perdió: {contenido[:80]!r}")

    @staticmethod
    def _sin_deco(fragmento):
        lineas = [l for l in fragmento.split("\n") if l.strip()]
        estaticas = {"PÁGINA"} | {""}
        relevantes = []
        for l in lineas:
            if ldp.DECORACION_RE.match(l) or l.startswith("PÁGINA"):
                continue
            relevantes.append(l)
        return len(relevantes) > 0


class PruebasRegresionOtrosDocumentos(unittest.TestCase):
    """Integración req. 11: los otros documentos no cambian estructuralmente."""

    def test_conteos_baseline(self):
        with open(os.path.join(REPO_ROOT, "documentos_config.json")) as f:
            cfg = json.load(f)
        docs = cfg["documents"] if isinstance(cfg, dict) and "documents" in cfg else cfg
        for d in docs:
            nombre = os.path.basename(d["reviewed_path"])
            ruta = os.path.join(REPO_ROOT, d["reviewed_path"])
            if nombre not in CONTEO_BASELINE:
                continue  # PDDU-Cuauhtémoc se prueba aparte
            chunks = ldp.process_document(
                ruta, d["titulo"], d.get("jurisdiccion", "Ciudad de México"),
                d["fuente"], d.get("tipo_documento", "Ley"))
            self.assertEqual(
                len(chunks), CONTEO_BASELINE[nombre],
                f"{nombre}: el conteo de chunks cambió respecto a la línea base pre-M1.1")

    def test_pddu_cuauhtemoc_intacto(self):
        ruta = os.path.join(REPO_ROOT, "leyes_cdmx", "PDDU-CUAUHTÉMOC_reviewed.txt")
        chunks = ldp.process_document(
            ruta, "Programa Delegacional de Desarrollo Urbano para la Delegación Cuauhtémoc",
            "Ciudad de México", "PENDIENTE: URL",
            tipo_documento="Programa de Desarrollo Urbano")
        self.assertEqual(len(chunks), 13,
                         "PDDU-Cuauhtémoc debe seguir produciendo 13 chunks")
        self.assertEqual([c["seccion"] for c in chunks],
                         ["1.1.1", "1.1.2", "1.1.3", "1.2.1", "1.2.2", "1.43",
                          "6.5", "7.0", "7.5", "8.3", "12.56", "14.45", "30.356"],
                         "mismas secciones (con sus falsos positivos históricos) que la línea base")
        self.assertEqual([c["titulo"] for c in chunks],
                         ["Capítulo 1", "Capítulo 1", "Capítulo 1", "Capítulo 1",
                          "Capítulo 1", "Capítulo 1", "Capítulo 6", "Capítulo 7",
                          "Capítulo 7", "Capítulo 8", "Capítulo 12",
                          "Capítulo 14", "Capítulo 30"])


if __name__ == "__main__":
    unittest.main()
