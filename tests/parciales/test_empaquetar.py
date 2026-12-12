"""Pruebas PARCIALES de `empaquetar` (eslabon 4): la recepcion de la respuesta.

Funcion pura: recibe texto, citas y uso; verifica las citas [n] y arma "Fuentes:".
Sin cita valida no se entrega nada que parezca respuesta: se deriva al arquitecto.
"""
from servicio import cadena

CITAS = {1: "OGUC art. 4.2.4", 2: "LGUC art. 116 bis"}
USO = {"input_tokens": 180, "output_tokens": 22, "total_tokens": 202}


def test_con_cita_valida_agrega_la_lista_de_fuentes():
    r = cadena.empaquetar("Aplica el criterio [2].", CITAS, USO)
    assert r["fuentes"] == ["LGUC art. 116 bis"]
    assert r["respuesta"].endswith("Fuentes:\n[2] LGUC art. 116 bis")


def test_sin_cita_se_deriva():
    r = cadena.empaquetar("Una respuesta sin ninguna cita.", CITAS, USO)
    assert r["respuesta"] == cadena.rag.SIN_CITA and r["fuentes"] == []


def test_una_cita_inexistente_no_cuenta():
    r = cadena.empaquetar("Esto dice [7].", CITAS, USO)
    assert r["fuentes"] == [] and r["respuesta"] == cadena.rag.SIN_CITA


def test_las_fuentes_salen_sin_repetir_y_en_orden():
    r = cadena.empaquetar("Primero [2], luego [1] y otra vez [2].", CITAS, USO)
    assert r["fuentes"] == ["OGUC art. 4.2.4", "LGUC art. 116 bis"]


def test_contrato_siempre_trae_respuesta_fuentes_y_costo():
    """Forma: tres claves, con o sin citas, con o sin uso de tokens."""
    for texto, uso in (("sin cita", USO), ("con cita [1]", USO), ("con cita [1]", {})):
        r = cadena.empaquetar(texto, CITAS, uso)
        assert set(r) == {"respuesta", "fuentes", "costo_usd"}
        assert isinstance(r["respuesta"], str) and isinstance(r["fuentes"], list)
