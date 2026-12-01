"""Pruebas DESDE FUERA: un cliente HTTP real contra el servicio en marcha (Bloque 36).

Idea de obra: es el ensayo en terreno. Quien consume la API (otro equipo, un front-end,
el jurado) llama por la red, sin conocer tu código. Aquí se ejecuta la misma tabla de casos.

1) En una terminal, arranca el servicio en modo simulado (sin Gemini ni costo):
       set SERVICIO_SIMULADO=1
       uvicorn servicio.main:app
2) En OTRA terminal, desde la raíz del repositorio:
       python cliente_externo.py
   Con otro puerto:  python cliente_externo.py http://127.0.0.1:8001
"""
import sys

import httpx2

from casos import CASOS, ejecutar_caso


def main(base_url):
    # Comprobación previa de salud: si el servicio no responde bien, no tiene sentido seguir.
    with httpx2.Client(base_url=base_url, timeout=5) as chk:
        res = chk.get("/salud")
        if res.status_code != 200:
            print(f"El servicio respondio con estado {res.status_code} en /salud.")
            return False

    cumplidos = 0
    with httpx2.Client(base_url=base_url, timeout=10) as cliente:
        for caso in CASOS:
            ok, estado, _ = ejecutar_caso(cliente, caso)
            veredicto = "PASA " if ok else "FALLA"
            print(
                f"{veredicto} {caso['id']} {caso['metodo']} "
                f"{caso['ruta']} -> esperado {caso['estado']}, "
                f"obtenido {estado}"
            )
            cumplidos += 1 if ok else 0
    print(f"\n{cumplidos} de {len(CASOS)} casos cumplidos")
    return cumplidos == len(CASOS)


if __name__ == "__main__":
    base = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8000"
    try:
        resultado = main(base)
    except httpx2.ConnectError:
        sys.exit(f"No se pudo conectar a {base}. Arranca el servicio.")
    except httpx2.TimeoutException:
        sys.exit(f"El servicio en {base} tardo demasiado. Arrancalo en modo simulado: set SERVICIO_SIMULADO=1")
    sys.exit(0 if resultado else 1)
