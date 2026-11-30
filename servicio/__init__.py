"""Servicio FastAPI del copiloto de ArquitectoChile (Bloque 35).

Las funciones del Módulo 2 viven en src/ y se importan por su nombre simple
(`import servicio_rag`). Esta línea agrega src/ al final de la ruta de búsqueda
para que el paquete `servicio` las encuentre al arrancar desde la raíz del repositorio.
"""
import os
import sys

_SRC = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src")
if _SRC not in sys.path:
    sys.path.append(_SRC)
