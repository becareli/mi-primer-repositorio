"""Prueba de CADENA: si un componente rompe su contrato, la API responde 500 limpio.

Rompemos a proposito `generar` (entrega una lista en vez de texto). La guardia de `empaquetar`
debe cortar, y el cliente no debe recibir ningun detalle interno.
"""
from fastapi.testclient import TestClient

from servicio import cadena
from servicio.main import app


def test_contrato_roto_en_generar_da_500_sin_detalles(monkeypatch):
    monkeypatch.setattr(cadena, "generar", lambda mensajes, modelo: (["no", "es", "texto"], {}))
    cliente = TestClient(app, raise_server_exceptions=False)
    r = cliente.post("/consultas", json={"pregunta": "¿Que es un edificio de uso publico?"})
    assert r.status_code == 500
    assert r.json() == {"codigo": "error_interno", "mensaje": "Ocurrio un error inesperado."}
