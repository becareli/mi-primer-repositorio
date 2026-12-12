"""Pruebas PARCIALES de `construir_prompt` (eslabon 2): la instruccion que se le da al modelo.

Es una funcion pura: no hay nada que simular. Lo importante es que el contexto vaya
delimitado y que cada cita [n] apunte a su fuente.
"""
from langchain_core.documents import Document
from langchain_core.messages import HumanMessage, SystemMessage

from servicio import cadena


def doc(texto, fuente, estado="VERIFICADO"):
    return Document(page_content=texto, metadata={"fuente": fuente, "estado": estado})


DOCS = [doc("Carga de ocupacion: 10 m2 por persona.", "OGUC art. 4.2.4"),
        doc("Informe favorable obligatorio.", "LGUC art. 116 bis")]


def test_el_contexto_va_numerado_y_dentro_de_etiquetas():
    mensajes, citas = cadena.construir_prompt(DOCS, "¿requiere informe?")
    humano = mensajes[-1].content
    assert "<contexto>" in humano and "</contexto>" in humano
    assert "[1] Carga de ocupacion" in humano and "[2] Informe favorable" in humano


def test_la_pregunta_viaja_en_el_mensaje_humano():
    mensajes, _ = cadena.construir_prompt(DOCS, "¿requiere informe?")
    assert "¿requiere informe?" in mensajes[-1].content


def test_las_citas_apuntan_a_su_fuente():
    _, citas = cadena.construir_prompt(DOCS, "q")
    assert citas == {1: "OGUC art. 4.2.4", 2: "LGUC art. 116 bis"}


def test_sin_documentos_no_hay_citas():
    _, citas = cadena.construir_prompt([], "q")
    assert citas == {}


def test_contrato_primero_el_sistema_y_despues_el_humano():
    """Forma: dos mensajes en orden fijo, citas con claves enteras. No mira el contenido."""
    for docs in ([], DOCS):
        mensajes, citas = cadena.construir_prompt(docs, "q")
        assert len(mensajes) == 2
        assert isinstance(mensajes[0], SystemMessage) and isinstance(mensajes[1], HumanMessage)
        assert all(isinstance(n, int) and isinstance(f, str) for n, f in citas.items())
