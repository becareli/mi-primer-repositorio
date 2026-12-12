"""Pruebas PARCIALES de las guardias de contrato (servicio/contratos.py y su registro en errores.py).

Se ensaya la valvula de control sola: que corte cuando debe, que diga QUIEN rompio el contrato
y que jamas copie el valor recibido (podria ser el texto de una consulta de un cliente).
"""
import asyncio
import json
import logging
from types import SimpleNamespace

import pytest

from servicio import errores
from servicio.contratos import ContratoIncumplido, Fragmento, exigir

SECRETO = "texto-privado-del-cliente-123"


def test_un_fragmento_completo_pasa():
    fragmentos = exigir(list[Fragmento], [{"texto": "t", "fuente": "OGUC", "estado": "VERIFICADO"}], "recuperar")
    assert fragmentos[0].fuente == "OGUC"


def test_falta_la_fuente_y_el_mensaje_nombra_componente_y_campo():
    with pytest.raises(ContratoIncumplido) as e:
        exigir(list[Fragmento], [{"texto": "t", "fuente": None, "estado": "x"}], "recuperar")
    mensaje = str(e.value)
    assert "recuperar" in mensaje and "fuente" in mensaje


def test_el_mensaje_nunca_repite_el_valor_recibido():
    with pytest.raises(ContratoIncumplido) as e:
        exigir(list[Fragmento], [{"texto": SECRETO, "fuente": 5, "estado": "x"}], "recuperar")
    assert SECRETO not in str(e.value)


def test_un_campo_de_mas_tambien_rompe_el_contrato():
    with pytest.raises(ContratoIncumplido):
        exigir(Fragmento, {"texto": "t", "fuente": "f", "estado": "e", "otro": 1}, "recuperar")


def test_el_manejador_de_500_registra_el_contrato_pero_no_se_lo_cuenta_al_cliente(caplog):
    peticion = SimpleNamespace(method="POST", url=SimpleNamespace(path="/consultas"))
    falla = ContratoIncumplido("El componente 'generar' rompio su contrato en: total_tokens.")
    with caplog.at_level(logging.ERROR, logger="servicio"):
        respuesta = asyncio.run(errores.error_interno(peticion, falla))
    assert respuesta.status_code == 500
    assert "generar" not in json.loads(respuesta.body)["mensaje"]
    assert "generar" in caplog.text
