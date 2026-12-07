"""Pruebas J-22: recuperación estructurada multi-instrumento (Tabla 22 y Cuadro 15).

Todo se ejecuta localmente con mocks: sin AWS, sin Aurora y sin psql.
El estado jurídico de los registros usados aquí es ficticio para las pruebas
técnicas y no constituye validación jurídica.
"""
import unittest
from unittest.mock import patch

import lambda_function
import retriever
from generar_respuesta import _build_context
from retriever import Table22NoRecords


FILA_CUADRO15 = {
    "actividad_id": "cuadro15_fila_003",
    "actividad": "Habitacional Unifamiliar.",
    "categoria": "Habitación",
    "subcategoria": "Vivienda",
    "zonificacion": "CB",
    "estado_original": "permitido",
    "fuente_archivo": "PDDU-CUAUHTÉMOC.pdf",
    "fuente_paginas": [64],
    "pendiente_revision": True,
    "nota": "[1]",
    "tipo_evidencia": "structured_row",
}


FILA_TABLA22 = {
    "actividad_id": "actividad_001",
    "actividad": "Vivienda",
    "categoria": "Habitación",
    "subcategoria": "Vivienda",
    "zonificacion": "HCS",
    "estado_original": "permitido (*)",
    "fuente_archivo": "PPCU_Hipodromo-80-81.pdf",
    "fuente_paginas": [80],
    "pendiente_revision": True,
    "tipo_evidencia": "structured_row",
}


class TestResolveInstrumento(unittest.TestCase):

    def test_zona_exclusiva_cb_resuelve_pddu_cuauhtemoc(self):
        self.assertEqual(
            retriever.resolve_instrumento(zonification="CB"),
            "ppdu_cuauhtemoc",
        )

    def test_zona_exclusiva_hcs_resuelve_ppcu_hipodromo(self):
        self.assertEqual(
            retriever.resolve_instrumento(zonification="HCS"),
            "ppcu_hipodromo",
        )

    def test_zona_comun_usa_instrumento_por_defecto(self):
        # Preserva el comportamiento previo a J-22.
        self.assertEqual(
            retriever.resolve_instrumento(zonification="H"),
            "ppcu_hipodromo",
        )
        self.assertEqual(
            retriever.resolve_instrumento(zonification=None),
            "ppcu_hipodromo",
        )

    def test_instrumento_desconocido_se_rechaza(self):
        with self.assertRaises(ValueError) as ctx:
            retriever.resolve_instrumento(instrumento="inexistente")
        self.assertIn("Instrumento estructurado no reconocido", str(ctx.exception))


class TestRetrieveLandUseInstrumento(unittest.TestCase):

    @patch("retriever._retrieve_land_use_local")
    def test_instrumento_explicito_pasa_documento_y_tabla(self, mock_local):
        mock_local.return_value = [dict(FILA_CUADRO15)]

        res = retriever.retrieve_land_use(
            activity="Habitacional Unifamiliar",
            zonification="CB",
            instrumento="ppdu_cuauhtemoc",
        )

        mock_local.assert_called_once()
        kwargs = mock_local.call_args.kwargs
        self.assertEqual(kwargs["documento_id"], "ppdu_cuauhtemoc")
        self.assertEqual(kwargs["tabla_id"], "cuadro_15")
        self.assertEqual(res[0]["estado_original"], "permitido")

    @patch("retriever._retrieve_land_use_local")
    def test_zona_exclusiva_cb_resuelve_instrumento_sin_explicito(self, mock_local):
        mock_local.return_value = []

        retriever.retrieve_land_use(activity="Vivienda", zonification="CB")

        kwargs = mock_local.call_args.kwargs
        self.assertEqual(kwargs["documento_id"], "ppdu_cuauhtemoc")
        self.assertEqual(kwargs["tabla_id"], "cuadro_15")

    @patch("retriever._retrieve_land_use_local")
    def test_zona_comun_sin_instrumento_preserva_hipodromo(self, mock_local):
        mock_local.return_value = []

        retriever.retrieve_land_use(activity="Vivienda", zonification="H")

        kwargs = mock_local.call_args.kwargs
        self.assertEqual(kwargs["documento_id"], "ppdu_hipodromo")
        self.assertEqual(kwargs["tabla_id"], "tabla_22")

    def test_zona_hcs_rechazada_para_cuadro_15(self):
        with self.assertRaises(ValueError) as ctx:
            retriever.retrieve_land_use(
                activity="Vivienda",
                zonification="HCS",
                instrumento="ppdu_cuauhtemoc",
            )
        self.assertIn("Zonificación no válida", str(ctx.exception))

    def test_zona_cb_rechazada_para_tabla_22(self):
        with self.assertRaises(ValueError) as ctx:
            retriever.retrieve_land_use(
                activity="Vivienda",
                zonification="CB",
                instrumento="ppcu_hipodromo",
            )
        self.assertIn("Zonificación no válida", str(ctx.exception))

    @patch("retriever._retrieve_land_use_aurora")
    def test_modo_aurora_propaga_documento_y_tabla(self, mock_aurora):
        mock_aurora.return_value = [dict(FILA_TABLA22)]
        mock_credentials = {"host": "x", "port": 5432}

        with patch(
            "retriever._get_aurora_credentials",
            return_value=mock_credentials,
        ):
            retriever.retrieve_land_use(
                activity="Vivienda",
                zonification="HCS",
                connection_mode="aurora",
            )

        kwargs = mock_aurora.call_args.kwargs
        self.assertEqual(kwargs["documento_id"], "ppdu_hipodromo")
        self.assertEqual(kwargs["tabla_id"], "tabla_22")


class TestRetrieveHybridMultiInstrumento(unittest.TestCase):

    @patch("retriever.retrieve")
    @patch("retriever.retrieve_land_use")
    def test_zona_cb_etiqueta_con_procedencia_del_cuadro_15(
        self, mock_land_use, mock_retrieve
    ):
        mock_retrieve.return_value = []
        mock_land_use.return_value = [dict(FILA_CUADRO15)]

        res = retriever.retrieve_hybrid(
            question="¿Es permitida la vivienda en CB?",
            activity="Habitacional Unifamiliar",
            zonification="CB",
        )

        mock_land_use.assert_called_once()
        self.assertEqual(
            mock_land_use.call_args.kwargs["instrumento"],
            "ppdu_cuauhtemoc",
        )
        self.assertEqual(len(res), 1)
        fila = res[0]
        self.assertEqual(fila["tipo_evidencia"], "structured_row")
        self.assertEqual(fila["documento_id"], "ppdu_cuauhtemoc")
        self.assertEqual(fila["tabla_id"], "cuadro_15")
        self.assertEqual(fila["tabla_nombre"], "Cuadro 15")
        self.assertEqual(
            fila["documento"],
            "Programa Delegacional de Desarrollo Urbano de Cuauhtémoc",
        )
        self.assertEqual(fila["instrumento"], "ppdu_cuauhtemoc")
        # Estado literal y nota conservados sin transformación.
        self.assertEqual(fila["estado_original"], "permitido")
        self.assertEqual(fila["nota"], "[1]")
        self.assertTrue(fila["pendiente_revision"])

    @patch("retriever.retrieve")
    @patch("retriever.retrieve_land_use")
    def test_zona_hcs_etiqueta_con_procedencia_de_tabla_22(
        self, mock_land_use, mock_retrieve
    ):
        mock_retrieve.return_value = []
        mock_land_use.return_value = [dict(FILA_TABLA22)]

        res = retriever.retrieve_hybrid(
            question="¿Es permitida la vivienda en HCS?",
            activity="Vivienda",
            zonification="HCS",
        )

        self.assertEqual(
            mock_land_use.call_args.kwargs["instrumento"],
            "ppcu_hipodromo",
        )
        self.assertEqual(res[0]["documento_id"], "ppdu_hipodromo")
        self.assertEqual(res[0]["tabla_id"], "tabla_22")
        self.assertEqual(res[0]["instrumento"], "ppcu_hipodromo")

    @patch("retriever.retrieve")
    @patch("retriever.retrieve_land_use")
    def test_sin_coincidencias_en_cuadro_15_lanza_table22norecords(
        self, mock_land_use, mock_retrieve
    ):
        mock_retrieve.return_value = []
        mock_land_use.return_value = []

        with self.assertRaises(Table22NoRecords) as ctx:
            retriever.retrieve_hybrid(
                question="¿Es permitida la vivienda en CB?",
                activity="Habitacional Unifamiliar",
                zonification="CB",
            )

        self.assertIn("Cuadro 15", str(ctx.exception))
        self.assertIn("no puede concluirse", str(ctx.exception).lower())

    @patch("retriever.retrieve")
    @patch("retriever.retrieve_land_use")
    def test_no_mezcla_registros_de_instrumentos_distintos(
        self, mock_land_use, mock_retrieve
    ):
        # Una consulta con CB solo debe leer del Cuadro 15: una sola llamada
        # a retrieve_land_use y ninguna fila de la Tabla 22.
        mock_retrieve.return_value = []
        mock_land_use.return_value = [dict(FILA_CUADRO15)]

        res = retriever.retrieve_hybrid(
            question="¿Es permitida la vivienda en CB?",
            activity="Habitacional Unifamiliar",
            zonification="CB",
        )

        mock_land_use.assert_called_once()
        documento_ids = {r.get("documento_id") for r in res}
        self.assertEqual(documento_ids, {"ppdu_cuauhtemoc"})


class TestCitasMultiInstrumento(unittest.TestCase):

    def test_cita_derivada_del_cuadro_15(self):
        fila = dict(FILA_CUADRO15)
        fila.update({
            "documento_id": "ppdu_cuauhtemoc",
            "tabla_id": "cuadro_15",
        })
        _, sources = _build_context([fila])

        source = sources[0]
        self.assertEqual(source["articulo"], "Cuadro 15")
        self.assertEqual(
            source["cita_legal"],
            "PDDU Cuauhtémoc, Cuadro 15 — Habitacional Unifamiliar. (CB)",
        )
        self.assertEqual(source["documento_id"], "ppdu_cuauhtemoc")
        self.assertEqual(source["tabla_id"], "cuadro_15")
        # Propagación de needs_review
        self.assertTrue(source["pendiente_revision"])

    def test_cita_derivada_de_tabla_22(self):
        fila = dict(FILA_TABLA22)
        fila.update({
            "documento_id": "ppdu_hipodromo",
            "tabla_id": "tabla_22",
        })
        _, sources = _build_context([fila])

        source = sources[0]
        self.assertEqual(source["articulo"], "Tabla 22")
        self.assertEqual(
            source["cita_legal"],
            "PPCU Hipódromo, Tabla 22 — Vivienda (HCS)",
        )

    def test_fila_sin_etiqueta_de_instrumento_mantiene_cita_previa(self):
        # Regresión: filas etiquetadas antes de J-22 (sin documento_id ni
        # tabla_id) conservan la cita previa de la Tabla 22 del PPCU.
        fila = dict(FILA_TABLA22)
        fila.pop("documento_id", None)
        fila.pop("tabla_id", None)
        _, sources = _build_context([fila])
        self.assertEqual(
            sources[0]["cita_legal"],
            "PPCU Hipódromo, Tabla 22 — Vivienda (HCS)",
        )


class TestParseRequestInstrumento(unittest.TestCase):

    def _event(self, body):
        return {"body": json_dumps(body)}

    def test_instrumento_opcional_se_parsea(self):
        question, top_k, activity, zonification, instrumento = (
            lambda_function._parse_request(
                self._event({
                    "question": "¿Es permitida la vivienda en CB?",
                    "activity": "Habitacional Unifamiliar",
                    "zonification": "CB",
                    "instrumento": "ppdu_cuauhtemoc",
                })
            )
        )
        self.assertEqual(instrumento, "ppdu_cuauhtemoc")
        self.assertEqual(activity, "Habitacional Unifamiliar")

    def test_instrumento_ausente_es_none(self):
        _, _, _, _, instrumento = lambda_function._parse_request(
            self._event({"question": "¿Qué normas aplican?"})
        )
        self.assertIsNone(instrumento)

    def test_instrumento_no_texto_se_rechaza(self):
        with self.assertRaises(ValueError) as ctx:
            lambda_function._parse_request(
                self._event({
                    "question": "¿Qué normas aplican?",
                    "instrumento": 123,
                })
            )
        self.assertIn("instrumento", str(ctx.exception).lower())


class TestNotasCeldaCuadro15(unittest.TestCase):
    """Transmisión de notas_celda (formato Cuadro 15: dict por zonificación)."""

    def get_fila_con_nota(self):
        # Fila real del Cuadro 15 (fila 3): nota [1] en la zonificación H.
        fila = dict(FILA_CUADRO15)
        fila["actividad_id"] = "cuadro15_fila_003"
        fila["zonificacion"] = "H"
        fila["nota"] = ""  # sin nota plana; la nota vive en notas_celda
        fila.pop("nota", None)
        fila["notas_celda"] = {"H": [1], "HM": [2]}
        fila.update({"documento_id": "ppdu_cuauhtemoc", "tabla_id": "cuadro_15"})
        return fila

    def test_nota_celda_de_la_zona_consultada_se_transmite(self):
        from generar_respuesta import _get_nota

        fila = self.get_fila_con_nota()
        self.assertEqual(_get_nota(fila, "H"), "1")
        self.assertEqual(_get_nota(fila, "HM"), "2")
        # Zona sin nota: vacío, nunca inventado.
        self.assertEqual(_get_nota(fila, "EA"), "")

    def test_fragmento_incluye_la_nota_de_la_celda(self):
        _, sources = _build_context([self.get_fila_con_nota()])
        source = sources[0]
        self.assertEqual(source.get("nota"), "1")
        self.assertIn("Nota: 1", source["fragmento"])

    def test_estado_con_asterisco_y_nota_celda_disponible_no_genera_advertencia(self):
        fila = self.get_fila_con_nota()
        fila["estado_original"] = "permitido"
        _, sources = _build_context([fila])
        self.assertNotIn("advertencia_nota_pendiente", sources[0])

    def test_cita_del_cuadro_15_con_nota_y_estado_literal(self):
        _, sources = _build_context([self.get_fila_con_nota()])
        source = sources[0]
        self.assertEqual(
            source["cita_legal"],
            "PDDU Cuauhtémoc, Cuadro 15 — Habitacional Unifamiliar. (H)",
        )
        self.assertEqual(source["estado_original"], "permitido")
        self.assertTrue(source["pendiente_revision"])


class TestRechazoInstrumentoZonaIncompatible(unittest.TestCase):

    @patch("retriever.retrieve")
    @patch("retriever.retrieve_land_use")
    def test_hybrid_con_hcs_y_cuadro_15_se_rechaza_sin_consultar(
        self, mock_land_use, mock_retrieve
    ):
        from retriever import StructuredRetrievalError

        with self.assertRaises(StructuredRetrievalError) as ctx:
            retriever.retrieve_hybrid(
                question="¿Es permitida la vivienda en HCS?",
                activity="Vivienda",
                zonification="HCS",
                instrumento="ppdu_cuauhtemoc",
            )

        # No se consultó la base ni se ejecutó semántica como sustituto.
        mock_land_use.assert_not_called()
        self.assertIn("HCS", str(ctx.exception))
        self.assertIn("Cuadro 15", str(ctx.exception))
        self.assertIn("no se consultó la base", str(ctx.exception).lower())


def json_dumps(obj):
    import json
    return json.dumps(obj)


if __name__ == "__main__":
    unittest.main()
