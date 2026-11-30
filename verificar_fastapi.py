"""Bloque 35: comprueba que FastAPI y sus librerías están instaladas.

    python verificar_fastapi.py      (con el entorno virtual activo)
"""
from importlib.metadata import PackageNotFoundError, version

for paquete in ("fastapi", "uvicorn", "pydantic", "httpx2"):
    try:
        print(paquete, version(paquete))
    except PackageNotFoundError:
        raise SystemExit(f"Falta {paquete}. Ejecuta: pip install -r requirements.txt")

from fastapi import FastAPI  # noqa: E402,F401
from pydantic import BaseModel  # noqa: E402,F401

print("Importaciones correctas")
