"""Pruebas del EJECUTOR de la Matriz (ejecutar_matriz.py): la regla con la que se juzga al servicio.

Si la regla que compara 'lo esperado' con la respuesta estuviera mal, la matriz diria PASA sin
razon. Son pruebas pequenas, sin red ni servicio: usan una respuesta falsa armada a mano.
"""
from types import SimpleNamespace

from ejecutar_matriz import huella, motivos_de_falla


def respuesta(estado, texto, datos=None):
    def json():
        if datos is None:
            raise ValueError("no es JSON")
        return datos
    return SimpleNamespace(status_code=estado, text=texto, json=json)


def test_cumple_cuando_estado_y_contenido_coinciden():
    esperado = {"estado": 200, "contiene": ["borrador_pendiente"]}
    assert motivos_de_falla(esperado, respuesta(200, "borrador_pendiente")) == []


def test_avisa_del_estado_distinto():
    esperado = {"estado": 422, "contiene": ["trace_id"]}
    assert motivos_de_falla(esperado, respuesta(200, "trace_id")) == ["estado 200, se esperaba 422"]


def test_avisa_de_lo_que_falta_y_de_lo_que_sobra():
    esperado = {"estado": 200, "contiene": ["a"], "no_contiene": ["b"]}
    assert motivos_de_falla(esperado, respuesta(200, "b")) == ["falta 'a'", "no debia aparecer 'b'"]


def test_exige_fuentes_cuando_se_piden_y_ninguna_cuando_no():
    con = {"fuentes": [{"norma": "OGUC", "estado": "VERIFICADO"}]}
    assert motivos_de_falla({"estado": 200, "con_fuentes": True}, respuesta(200, "", con)) == []
    sin = motivos_de_falla({"estado": 200, "con_fuentes": False}, respuesta(200, "", con))
    assert sin and "se esperaba ninguna" in sin[0]
    faltan = motivos_de_falla({"estado": 200, "con_fuentes": True}, respuesta(200, "", {"fuentes": []}))
    assert faltan and "se esperaba alguna" in faltan[0]


def test_una_respuesta_sin_json_es_un_motivo_y_no_una_excepcion():
    motivos = motivos_de_falla({"estado": 200, "con_fuentes": True}, respuesta(200, "texto"))
    assert isinstance(motivos, list) and motivos


def test_contrato_los_motivos_son_una_lista_de_textos():
    esperado = {"estado": 200, "contiene": ["x"], "con_fuentes": False}
    for r in (respuesta(500, ""), respuesta(200, "x", {"fuentes": []})):
        motivos = motivos_de_falla(esperado, r)
        assert isinstance(motivos, list) and all(isinstance(m, str) for m in motivos)


def test_la_huella_cambia_si_cambia_un_escenario():
    uno = [{"id": "MP-01", "esperado": {"estado": 200}}]
    otro = [{"id": "MP-01", "esperado": {"estado": 201}}]
    assert huella(uno) == huella(list(uno))
    assert huella(uno) != huella(otro)
