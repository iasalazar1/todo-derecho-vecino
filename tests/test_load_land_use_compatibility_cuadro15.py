"""Pruebas de validación local del Cuadro 15 del PDDU Cuauhtémoc (J-22).

Solo validación: ninguna prueba escribe en Aurora ni ejecuta DDL.
La carga del Cuadro 15 requiere cambios de esquema autorizados.
"""
import json
from collections import Counter
from pathlib import Path

import pytest

from scripts import load_land_use_compatibility as loader


CUADRO15_JSON = Path(loader.CUADRO15_DEFAULT_JSON)


def test_validate_cuadro15_preserves_all_rows_cells_and_notes():
    filas, celdas = loader.validate_cuadro15(CUADRO15_JSON)

    assert len(filas) == 118
    assert len(celdas) == 118 * 7  # 7 zonificaciones por fila
    assert len({fila["actividad_id"] for fila in filas}) == 118
    assert {
        (fila["documento_id"], fila["tabla_id"]) for fila in filas
    } == {("ppdu_cuauhtemoc", "cuadro_15")}
    assert Counter(celda["estado_original"] for celda in celdas) == {
        "permitido": 283,
        "prohibido": 543,
    }
    # Las 10 notas de celda se conservan tal como fueron recuperadas.
    assert sum(1 for celda in celdas if celda["nota_celda"]) == 10
    # Procedencia literal: archivo fuente y páginas del PDF.
    assert all(celda["fuente_archivo"] == "PDDU-CUAUHTÉMOC.pdf" for celda in celdas)
    assert all(
        json.loads(celda["fuente_paginas"])
        and json.loads(celda["fuente_paginas"])[0] >= 64
        for celda in celdas
    )


def test_validate_cuadro15_rejects_state_outside_literals(tmp_path):
    source = json.loads(CUADRO15_JSON.read_text(encoding="utf-8"))
    source["filas"][0]["zonificaciones"]["H"] = "autorizado"
    invalid_json = tmp_path / "cuadro15_invalid.json"
    invalid_json.write_text(json.dumps(source), encoding="utf-8")

    with pytest.raises(ValueError, match="estado no admitido"):
        loader.validate_cuadro15(invalid_json)


def test_validate_cuadro15_rejects_missing_zone(tmp_path):
    source = json.loads(CUADRO15_JSON.read_text(encoding="utf-8"))
    del source["filas"][0]["zonificaciones"]["CB"]
    invalid_json = tmp_path / "cuadro15_invalid.json"
    invalid_json.write_text(json.dumps(source), encoding="utf-8")

    with pytest.raises(ValueError, match="7 zonificaciones"):
        loader.validate_cuadro15(invalid_json)


def test_cuadro15_mode_never_writes_and_reports_pending_schema(monkeypatch, capsys):
    # --cuadro-15 --apply debe rechazarse sin conectarse a nada.
    exit_code = loader.main(["--cuadro-15", "--apply"])
    assert exit_code == 1
    out = capsys.readouterr()
    assert "no admite carga" in out.err
    assert "Cambios de esquema" in out.err or "esquema" in out.err


def test_cuadro15_validation_mode_reports_counts_without_aurora(capsys):
    exit_code = loader.main(["--cuadro-15"])
    assert exit_code == 0
    out = capsys.readouterr()
    assert "Filas validadas: 118" in out.out
    assert "Celdas validadas: 826" in out.out
    assert "no se conectó ni escribió en Aurora" in out.out
