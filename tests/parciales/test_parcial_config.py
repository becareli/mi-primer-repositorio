"""Pruebas PARCIALES de la configuracion (servicio/config.py).

Idea de obra: la "planilla de condiciones" se ensaya sola. Cada prueba parte con el entorno
LIMPIO (monkeypatch borra las variables) y usa valores FALSOS: nunca una clave real.
El entorno real del equipo no se toca ni se lee.
"""
import pytest

from servicio import config

CLAVE_FALSA = "clave-falsa-123"


@pytest.fixture(autouse=True)
def entorno_limpio(monkeypatch):
    monkeypatch.setattr(config, "_cargado", True)  # no releer el archivo de variables del equipo
    for nombre in ("GEMINI_API_KEY", "ENTORNO", "SERVICIO_SIMULADO"):
        monkeypatch.delenv(nombre, raising=False)


def test_entorno_por_omision_es_desarrollo():
    assert config.entorno() == "desarrollo"


def test_sin_clave_el_estado_lo_dice_y_pedir_la_clave_falla_claro():
    assert config.estado_modelo() == "sin clave"
    with pytest.raises(config.ConfiguracionIncompleta, match="GEMINI_API_KEY"):
        config.clave_modelo()


def test_con_clave_se_informa_configurado_y_se_entrega_al_pedirla(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", CLAVE_FALSA)
    assert config.estado_modelo() == "configurado"
    assert config.clave_modelo() == CLAVE_FALSA


def test_el_modo_simulado_manda_sobre_la_clave(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", CLAVE_FALSA)
    monkeypatch.setenv("SERVICIO_SIMULADO", "1")
    assert config.estado_modelo() == "simulado"


def test_contrato_el_estado_del_modelo_nunca_revela_la_clave(monkeypatch):
    """Forma: el estado es uno de tres textos fijos, con o sin clave."""
    for clave in (None, CLAVE_FALSA):
        if clave:
            monkeypatch.setenv("GEMINI_API_KEY", clave)
        estado = config.estado_modelo()
        assert estado in {"simulado", "configurado", "sin clave"}
        assert CLAVE_FALSA not in estado
