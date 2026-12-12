"""Pruebas PARCIALES de `generar` (eslabon 3): la llamada al modelo.

Doble 1 (respuesta fija): un modelo de mentira que contesta siempre lo mismo.
Doble 2 (espia): ademas guarda lo que recibio, para comprobar QUE le entregamos al modelo.
"""
from langchain_core.messages import AIMessage

from servicio import cadena


class ModeloFijo:
    def __init__(self, contenido, uso=None):
        self.contenido, self.uso = contenido, uso

    def invoke(self, mensajes):
        return AIMessage(content=self.contenido, usage_metadata=self.uso)


class ModeloEspia(ModeloFijo):
    def __init__(self):
        super().__init__("ok [1]")
        self.recibido = None

    def invoke(self, mensajes):
        self.recibido = mensajes
        return super().invoke(mensajes)


def test_devuelve_el_texto_sin_espacios_sobrantes():
    texto, _ = cadena.generar(["m"], ModeloFijo("  Respuesta [1]  \n"))
    assert texto == "Respuesta [1]"


def test_une_los_bloques_cuando_el_modelo_devuelve_una_lista():
    texto, _ = cadena.generar(["m"], ModeloFijo([{"text": "Hola "}, {"text": "[1]"}]))
    assert texto == "Hola [1]"


def test_sin_usage_metadata_el_uso_es_un_dict_vacio():
    _, uso = cadena.generar(["m"], ModeloFijo("ok"))
    assert uso == {}


def test_el_modelo_recibe_exactamente_los_mensajes_armados():
    espia = ModeloEspia()
    mensajes = ["sistema", "humano"]
    cadena.generar(mensajes, espia)
    assert espia.recibido == mensajes


def test_contrato_devuelve_texto_y_uso_con_su_forma():
    """Forma: (str, dict), tambien cuando el modelo no informa tokens."""
    for uso in (None, {"input_tokens": 10, "output_tokens": 5, "total_tokens": 15}):
        texto, uso_salida = cadena.generar(["m"], ModeloFijo("ok", uso))
        assert isinstance(texto, str) and isinstance(uso_salida, dict)
