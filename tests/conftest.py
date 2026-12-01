"""Preparación común de las pruebas: modelo simulado y carpetas temporales.

Idea de obra: se ensaya en un banco de pruebas aparte. Nada llama a Gemini (sin clave, sin
costo) y los registros y la bandeja de las pruebas no ensucian el repositorio.
"""
import sys
from pathlib import Path

import pytest

RAIZ = str(Path(__file__).resolve().parent.parent)
if RAIZ not in sys.path:
    sys.path.insert(0, RAIZ)  # para importar "casos" y "servicio" desde la raíz del repositorio


@pytest.fixture(scope="session", autouse=True)
def banco_de_pruebas(tmp_path_factory):
    from servicio import logica

    mp = pytest.MonkeyPatch()
    temporal = tmp_path_factory.mktemp("servicio")
    mp.setenv("SERVICIO_SIMULADO", "1")
    mp.setattr(logica.rag, "CARPETA_BANDEJA", str(temporal / "bandeja_salida"))
    logica.rag.configurar_logs(str(temporal / "logs"))
    logica.rag.logger.handlers = [h for h in logica.rag.logger.handlers if h.__class__.__name__ == "FileHandler"]
    logica._logs_listos = True
    yield
    mp.undo()
