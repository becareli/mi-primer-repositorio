"""Pruebas PARCIALES de la eleccion del modelo y su respaldo (servicio/respaldo.py, Bloque 41).

Tres grupos: (1) la ELECCION: que el respaldo nunca entre solo; (2) el CONTRATO, que se ejecuta
contra cada implementacion (la real se OMITE, con el motivo a la vista, si no hay clave);
(3) el nombre que se muestra. Todo con valores falsos y sin red.
"""
import pytest
from langchain_core.messages import HumanMessage, SystemMessage

from servicio import config
from servicio.respaldo import ModeloNoDisponible, ModeloReal, ModeloRespaldo, ModeloSimulado, elegir_modelo

MENSAJES = [SystemMessage(content="Responde con el contexto."),
            HumanMessage(content="<contexto>\n[1] Un texto de la norma.\n</contexto>\n\nPregunta: ¿Que es?")]


@pytest.fixture(autouse=True)
def entorno_limpio(monkeypatch):
    """Cada prueba parte sin variables y sin releer el archivo de variables del equipo."""
    monkeypatch.setattr(config, "_cargado", True)
    for nombre in ("GEMINI_API_KEY", "MODELO", "PERMITIR_RESPALDO", "SERVICIO_SIMULADO"):
        monkeypatch.delenv(nombre, raising=False)


# --- 1. La eleccion ---------------------------------------------------------------------------
def test_con_servicio_simulado_atiende_el_simulado(monkeypatch):
    monkeypatch.setenv("SERVICIO_SIMULADO", "1")
    assert elegir_modelo().nombre == "simulado"


def test_modelo_real_sin_clave_y_sin_permiso_falla_a_la_vista(monkeypatch):
    monkeypatch.setenv("MODELO", "real")
    with pytest.raises(ModeloNoDisponible) as error:
        elegir_modelo()
    assert "GEMINI_API_KEY" in str(error.value)


def test_el_respaldo_solo_entra_si_alguien_lo_permite(monkeypatch):
    monkeypatch.setenv("MODELO", "real")
    monkeypatch.setenv("PERMITIR_RESPALDO", "1")
    assert elegir_modelo().nombre == "respaldo"


def test_permitir_el_respaldo_no_cambia_nada_si_no_se_pide_el_real(monkeypatch):
    monkeypatch.setenv("MODELO", "simulado")
    monkeypatch.setenv("PERMITIR_RESPALDO", "1")
    assert elegir_modelo().nombre == "simulado"


def test_con_clave_atiende_el_real_y_la_clave_no_se_cuela_en_nada(monkeypatch):
    monkeypatch.setenv("MODELO", "real")
    monkeypatch.setenv("GEMINI_API_KEY", "clave-de-prueba")
    modelo = elegir_modelo()
    assert modelo.nombre == "real" and "clave-de-prueba" not in repr(modelo)


def test_modelo_con_un_valor_desconocido_no_se_ignora(monkeypatch):
    monkeypatch.setenv("MODELO", "gemini")
    with pytest.raises(ModeloNoDisponible):
        elegir_modelo()


# --- 2. El contrato, contra cada implementacion ---------------------------------------------
@pytest.fixture(params=[pytest.param(ModeloSimulado, id="simulado"),
                        pytest.param(ModeloRespaldo, id="respaldo"),
                        pytest.param(ModeloReal, id="real")])
def modelo(request):
    clase = request.param
    if clase is ModeloReal:
        motivo = ModeloReal.motivo_no_disponible()
        if motivo:
            pytest.skip(f"modelo real no disponible: {motivo}")
    return clase()


def test_contrato_invoke_devuelve_contenido_de_texto(modelo):
    from servicio_rag import texto_de
    assert isinstance(texto_de(modelo.invoke(MENSAJES).content), str)


def test_contrato_el_uso_de_tokens_es_un_dict_de_enteros_o_no_viene(modelo):
    uso = getattr(modelo.invoke(MENSAJES), "usage_metadata", None)
    assert uso is None or all(isinstance(v, int) for k, v in uso.items() if k.endswith("tokens"))


def test_contrato_tiene_un_nombre_que_se_puede_mostrar(modelo):
    assert modelo.nombre in ("simulado", "respaldo", "real")
