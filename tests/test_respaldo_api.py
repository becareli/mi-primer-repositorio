"""Pruebas de CADENA del respaldo: /salud y las consultas dicen la verdad sobre el modelo.

La regla de oro: nadie debe enterarse del respaldo por casualidad. Se ve en /salud, y si el modelo
real no esta y nadie permitio el respaldo, el servicio falla a la vista con un 503 claro.
"""
import pytest
from fastapi.testclient import TestClient

from servicio import config
from servicio.main import app

cliente = TestClient(app, raise_server_exceptions=False)


@pytest.fixture(autouse=True)
def entorno_limpio(monkeypatch):
    monkeypatch.setattr(config, "_cargado", True)
    for nombre in ("GEMINI_API_KEY", "MODELO", "PERMITIR_RESPALDO", "SERVICIO_SIMULADO"):
        monkeypatch.delenv(nombre, raising=False)


def test_salud_dice_que_modelo_atiende(monkeypatch):
    monkeypatch.setenv("SERVICIO_SIMULADO", "1")
    r = cliente.get("/salud")
    assert r.status_code == 200 and r.json()["modelo_activo"] == "simulado"


def test_salud_marca_el_respaldo_cuando_atiende(monkeypatch):
    monkeypatch.setenv("MODELO", "real")
    monkeypatch.setenv("PERMITIR_RESPALDO", "1")
    r = cliente.get("/salud")
    assert r.status_code == 200 and r.json()["modelo_activo"] == "respaldo"


def test_salud_falla_con_503_si_no_hay_modelo_ni_permiso(monkeypatch):
    monkeypatch.setenv("MODELO", "real")
    r = cliente.get("/salud")
    assert r.status_code == 503
    assert r.json()["modelo_activo"] == "ninguno" and "GEMINI_API_KEY" in r.json()["motivo"]


def test_consultar_sin_modelo_ni_permiso_responde_503_claro(monkeypatch):
    monkeypatch.setenv("MODELO", "real")
    r = cliente.post("/consultas", json={"pregunta": "¿Que es un edificio de uso publico?"})
    assert r.status_code == 503 and r.json()["codigo"] == "modelo_no_disponible"


def test_consultar_con_respaldo_responde_y_no_inventa_otro_modelo(monkeypatch):
    monkeypatch.setenv("MODELO", "real")
    monkeypatch.setenv("PERMITIR_RESPALDO", "1")
    r = cliente.post("/consultas", json={"pregunta": "¿Que es un edificio de uso publico?"})
    assert r.status_code == 200 and r.json()["estado"] == "borrador_pendiente"
