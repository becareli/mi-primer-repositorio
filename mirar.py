"""Muestra la respuesta del servicio a una peticion, sin red y con el modelo simulado.

Uso:
    python mirar.py GET /salud
    python mirar.py POST /consultas "{\"pregunta\": \"Hola?\"}"
El cuerpo es JSON. En PowerShell 5.1 las comillas dobles se pierden: usa mirar.py con un
archivo (python mirar.py POST /consultas @cuerpo.json) o la forma de una linea con python -c.
"""
import json
import logging
import os
import sys

os.environ["SERVICIO_SIMULADO"] = "1"
os.environ["MODELO"] = "simulado"

from fastapi.testclient import TestClient  # noqa: E402
from servicio.main import app  # noqa: E402


def main(argumentos):
    if len(argumentos) < 2:
        print(__doc__)
        return 2
    metodo, ruta = argumentos[0].upper(), argumentos[1]
    cuerpo = None
    if len(argumentos) > 2:
        texto = argumentos[2]
        if texto.startswith("@"):
            texto = open(texto[1:], encoding="utf-8").read()
        cuerpo = json.loads(texto)
    logging.disable(logging.CRITICAL)  # sin el ruido de los registros: solo estado y cuerpo
    r = TestClient(app).request(metodo, ruta, json=cuerpo)
    print(f"estado {r.status_code}")
    print(json.dumps(r.json(), ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
