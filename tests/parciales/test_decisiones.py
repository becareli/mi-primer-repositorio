"""Pruebas del verificador de decisiones y limitaciones, y la que fija lo que dice LIM-01."""
import pytest
from fastapi.testclient import TestClient

import verificar_decisiones as v
from servicio.main import app


def test_las_decisiones_se_leen_con_sus_campos():
    decisiones = v.leer_decisiones()
    assert "D-01" in decisiones
    assert decisiones["D-01"]["Estado"] == "vigente"
    assert "LIM-01" in decisiones["D-03"]["Costo"]


def test_una_decision_sin_costo_no_pasa():
    decisiones = {f"D-0{i}": {"Estado": "vigente", "Contexto": "x", "Decisión": "x",
                              "Alternativas descartadas": "x"} for i in range(1, 6)}
    ok, evidencia = v.decisiones_completas(decisiones)
    assert not ok
    assert "Costo" in evidencia


def test_un_costo_de_una_palabra_no_pasa():
    decisiones = {"D-01": {"Alternativas descartadas": "x" * 40, "Costo": "Ninguno."}}
    ok, evidencia = v.costos_reales(decisiones)
    assert not ok
    assert "D-01" in evidencia


def test_las_limitaciones_se_leen_de_la_tabla():
    filas = v.leer_limitaciones()
    assert filas["LIM-02"]["riesgo"] == "R-01"
    assert "ataques:A-07" in filas["LIM-02"]["origen"]


def test_toda_limitacion_declarada_esta_registrada():
    ok, evidencia = v.limitaciones_completas(v.leer_limitaciones())
    assert ok, evidencia


def test_una_limitacion_declarada_y_no_registrada_se_nombra():
    filas = v.leer_limitaciones()
    filas.pop("LIM-02")
    ok, evidencia = v.limitaciones_completas(filas)
    assert not ok
    assert "ataques:A-07" in evidencia


def test_un_id_dentro_de_otra_palabra_no_cuenta_como_decision():
    assert v.ID_D.findall("Folio ABCD-12 y D-03.") == ["D-03"]


def test_el_riesgo_debe_listar_los_origenes_de_la_limitacion(monkeypatch):
    riesgo = dict(v.riesgos.RIESGOS[0], id="R-01", limites=["A-99"])
    otros = [r for r in v.riesgos.RIESGOS if r["id"] != "R-01"]
    monkeypatch.setattr(v.riesgos, "RIESGOS", otros + [riesgo])
    ok, evidencia = v.limitaciones_utiles(v.leer_limitaciones())
    assert not ok
    assert "A-07" in evidencia


def test_limitacion_lim_01_una_pregunta_ajena_igual_recibe_una_norma(monkeypatch):
    """Documenta lo que NO hace: ver LIM-01 en docs/limitaciones.md.

    Con el modelo y los embeddings simulados no hay umbral de relevancia: una pregunta que nada
    tiene que ver con el corpus recibe igual un borrador con una fuente. Si alguien lo arregla,
    esta prueba falla y hay que actualizar LIM-01 y D-03."""
    monkeypatch.setenv("SERVICIO_SIMULADO", "1")
    r = TestClient(app).post("/consultas", json={"pregunta": "¿Cómo se prepara un asado para quince personas?"})
    assert r.status_code == 200
    assert r.json()["estado"] == "borrador_pendiente"
    assert r.json()["fuentes"]
