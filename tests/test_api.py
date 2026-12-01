"""Pruebas DESDE DENTRO: pytest llama a la aplicación sin servidor ni red (Bloque 36).

Ejecutar desde la raíz del repositorio:  python -m pytest tests -q
"""
import pytest
from fastapi.testclient import TestClient

from casos import CASOS, ejecutar_caso
from servicio import logica
from servicio.main import app

cliente = TestClient(app, raise_server_exceptions=False)


@pytest.mark.parametrize("caso", CASOS, ids=[c["id"] for c in CASOS])
def test_caso(caso):
    ok, estado, cuerpo = ejecutar_caso(cliente, caso)
    assert ok, (
        f"{caso['id']}: esperado {caso['estado']} con "
        f"{caso['contiene']!r}, obtenido {estado}: {cuerpo[:80]}"
    )


def test_error_500_no_filtra_detalles(monkeypatch):
    """Una falla imprevista responde 500 genérico: ni la clave ni el texto de la excepción salen al cliente."""
    def falla(pregunta):
        raise RuntimeError("clave secreta abc123")

    monkeypatch.setattr(logica, "responder", falla)
    r = cliente.post("/consultas", json={"pregunta": "Hola, que tal?"})
    assert r.status_code == 500
    assert r.json()["codigo"] == "error_interno"
    assert "abc123" not in r.text and "RuntimeError" not in r.text


def test_el_error_no_repite_lo_que_envio_el_cliente():
    """Privacidad (RNF-02): el 422 nombra el campo, pero no copia el valor recibido."""
    correo = "cliente.prueba@ejemplo.cl"
    r = cliente.post("/consultas", json={"pregunta": correo + "a" * 1100})  # demasiado larga: se rechaza
    assert r.status_code == 422
    assert correo not in r.text
