"""Pruebas de la configuracion (Bloque 38): la clave se lee al usarla y nunca se revela.

Ejecutar desde la raiz del repositorio:  python -m pytest tests -q
Todas usan claves FALSAS: nunca pongas una clave real en una prueba.
"""
import pytest
from fastapi.testclient import TestClient

from servicio import config
from servicio.main import app

CLAVE_FALSA = "clave-falsa-123"


@pytest.fixture(autouse=True)
def entorno_limpio(monkeypatch):
    """Cada prueba parte sin variables y sin releer el .env real del equipo."""
    monkeypatch.setattr(config, "_cargado", True)
    for nombre in ("GEMINI_API_KEY", "ENTORNO", "SERVICIO_SIMULADO"):
        monkeypatch.delenv(nombre, raising=False)


def test_entorno_tiene_valor_por_omision():
    assert config.entorno() == "desarrollo"


def test_entorno_lee_la_variable(monkeypatch):
    monkeypatch.setenv("ENTORNO", "produccion")
    assert config.entorno() == "produccion"


def test_sin_clave_se_dice_y_la_funcion_falla_con_mensaje_claro():
    assert config.estado_modelo() == "sin clave"
    with pytest.raises(config.ConfiguracionIncompleta, match="GEMINI_API_KEY"):
        config.clave_modelo()


def test_con_clave_se_entrega_solo_al_pedirla(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", CLAVE_FALSA)
    assert config.estado_modelo() == "configurado"
    assert config.clave_modelo() == CLAVE_FALSA


def test_modo_simulado_se_informa(monkeypatch):
    monkeypatch.setenv("SERVICIO_SIMULADO", "1")
    assert config.estado_modelo() == "simulado"


def test_salud_informa_el_estado_pero_nunca_la_clave(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", CLAVE_FALSA)
    r = TestClient(app).get("/salud")
    assert r.status_code == 200
    assert r.json() == {"estado": "ok", "modelo_activo": "real", "entorno": "desarrollo", "modelo": "configurado"}
    assert CLAVE_FALSA not in r.text
