"""Pruebas del registro de la prueba de transferencia, con datos de mentira (no los de tu prueba real)."""
import pytest

import registrar_transferencia as reg
import transferencia as t
import verificar_transferencia as v

PASADA_MALA = {"numero": 1, "minutos": 34, "preguntas_al_autor": 2, "llego_a_respuesta": True}
PASADA_BUENA = {"numero": 2, "minutos": 19, "preguntas_al_autor": 0, "llego_a_respuesta": True}


def observacion(id_, pasada=1, pregunto=False, causa="documentacion", **extra):
    base = {"id": id_, "pasada": pasada, "momento": "usar la API", "que_paso": "algo", "pregunto": pregunto,
            "causa": causa, "arreglo": "algo", "estado": "resuelta"}
    return {**base, **extra}


def test_la_meta_exige_tiempo_y_cero_preguntas():
    assert reg.cumple(PASADA_BUENA)
    assert not reg.cumple({**PASADA_BUENA, "minutos": 31})
    assert not reg.cumple({**PASADA_BUENA, "preguntas_al_autor": 1})
    assert not reg.cumple({**PASADA_BUENA, "llego_a_respuesta": False})


def test_sin_pasadas_la_meta_no_se_cumple(monkeypatch):
    monkeypatch.setattr(t, "PASADAS", [])
    ok, evidencia = v.meta_cumplida()
    assert not ok and "ninguna pasada" in evidencia


def test_las_preguntas_de_cada_pasada_coinciden(monkeypatch):
    monkeypatch.setattr(t, "PASADAS", [PASADA_MALA])
    monkeypatch.setattr(t, "OBSERVACIONES", [observacion("T-01", pregunto=True), observacion("T-02", pregunto=True)])
    ok, _ = v.preguntas_coherentes()
    assert ok


def test_una_pregunta_de_mas_se_detecta(monkeypatch):
    monkeypatch.setattr(t, "PASADAS", [PASADA_MALA])
    monkeypatch.setattr(t, "OBSERVACIONES", [observacion("T-01", pregunto=True)])
    ok, evidencia = v.preguntas_coherentes()
    assert not ok
    assert "pasada 1" in evidencia


def test_un_producto_sin_limitacion_no_pasa(monkeypatch):
    monkeypatch.setattr(t, "OBSERVACIONES", [observacion("T-05", causa="producto", ref="pendiente")])
    ok, evidencia = v.productos_declarados()
    assert not ok
    assert "T-05" in evidencia


def test_un_arreglo_anotado_y_no_hecho_se_detecta(monkeypatch):
    monkeypatch.setattr(t, "OBSERVACIONES",
                        [observacion("T-01", verificacion=("docs/api.md", "frase que no existe en ninguna parte"))])
    ok, evidencia = v.arreglos_aplicados()
    assert not ok
    assert "T-01" in evidencia


def test_un_arreglo_hecho_se_acepta(monkeypatch):
    monkeypatch.setattr(t, "OBSERVACIONES", [observacion("T-01", verificacion=("docs/api.md", "Referencia de la API"))])
    ok, _ = v.arreglos_aplicados()
    assert ok


def test_la_huella_cambia_si_cambia_una_observacion(monkeypatch):
    monkeypatch.setattr(t, "OBSERVACIONES", [observacion("T-01")])
    antes = reg.huella()
    monkeypatch.setattr(t, "OBSERVACIONES", [observacion("T-01", que_paso="otra cosa")])
    assert reg.huella() != antes
