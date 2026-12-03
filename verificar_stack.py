"""Bloque 38: levanta la composicion, la somete a siete comprobaciones y SIEMPRE la apaga.

    python verificar_stack.py

Requiere: Docker Desktop abierto, los puertos 8000 y 8080 libres y `pip install -r requirements-dev.txt`.
Idea de obra: es la prueba de funcionamiento de la obra completa con los dos servicios conectados.

Seguridad: corre SIEMPRE en modo simulado y sin tu clave real, aunque tu .env tenga una:
el valor puesto en esta terminal manda sobre el del .env. Asi la verificacion no gasta dinero.
"""
import json
import os
import subprocess
import sys

import httpx2

from casos import CASOS, ejecutar_caso

API = "http://127.0.0.1:8000"
INTERFAZ = "http://127.0.0.1:8080"
PREGUNTA = "Que es un edificio de uso publico?"
# Las variables de esta terminal pisan al .env: modo simulado y clave vacia, siempre.
ENTORNO_PRUEBA = {**os.environ, "SERVICIO_SIMULADO": "1", "GEMINI_API_KEY": ""}


def compose(*args):
    r = subprocess.run(["docker", "compose", *args], capture_output=True, text=True, env=ENTORNO_PRUEBA)
    return r.returncode, (r.stdout + r.stderr).strip()


def ultima_linea(texto):
    lineas = [ln for ln in texto.splitlines() if ln.strip()]
    return lineas[-1][:150] if lineas else "sin mensaje"


def configuracion_valida():
    codigo, texto = compose("config", "--quiet")  # --quiet: no imprime los valores (ni secretos)
    return (codigo == 0), "compose.yaml es valido" if codigo == 0 else ultima_linea(texto)


def arranca():
    # --wait: "up" no termina hasta que los servicios estan sanos. La API importa Chroma, LangChain
    # y LangGraph, asi que se le da hasta 3 minutos (la primera construccion tarda mas).
    codigo, texto = compose("up", "-d", "--build", "--wait", "--wait-timeout", "180")
    return (codigo == 0), "docker compose up --wait termino sin errores" if codigo == 0 else ultima_linea(texto)


def filas_ps():
    _, texto = compose("ps", "--format", "json")
    texto = texto.strip()
    if texto.startswith("["):  # algunas versiones devuelven una lista; otras, una fila por linea
        return json.loads(texto)
    return [json.loads(ln) for ln in texto.splitlines() if ln.strip().startswith("{")]


def servicios_sanos():
    estados = {f["Service"]: (f.get("Health") or f.get("State")) for f in filas_ps()}
    ok = len(estados) >= 2 and set(estados.values()) == {"healthy"}
    return ok, f"servicios: {estados}"


def api_responde():
    r = httpx2.get(API + "/salud", timeout=5)
    cuerpo = r.json()
    ok = r.status_code == 200 and cuerpo.get("estado") == "ok" and cuerpo.get("modelo") == "simulado"
    return ok, f"GET {API}/salud -> {cuerpo}"


def interfaz_llega_a_la_api():
    r1 = httpx2.get(INTERFAZ + "/preguntar", params={"texto": PREGUNTA}, timeout=30)
    r2 = httpx2.get(INTERFAZ + "/calcular", params={"destino": "oficinas", "superficie_m2": 1500}, timeout=30)
    ok = (r1.status_code == 200 and "borrador_pendiente" in r1.text
          and r2.status_code == 200 and r2.json().get("uso_publico") is True)
    return ok, f"/preguntar {r1.status_code}, /calcular {r2.status_code} (oficinas 1500 m2 -> uso publico)"


def casos_pasan():
    with httpx2.Client(base_url=API, timeout=30) as cliente:
        resultados = [ejecutar_caso(cliente, c) for c in CASOS]
    bien = sum(1 for ok, _, _ in resultados if ok)
    return bien == len(CASOS), f"{bien} de {len(CASOS)} casos en la API"


def baja_limpia():
    compose("down")
    _, restantes = compose("ps", "-q")
    return restantes == "", "no queda ningun contenedor del proyecto" if restantes == "" else "quedan contenedores"


COMPROBACIONES = [
    ("STK-1", "compose.yaml valido", configuracion_valida),
    ("STK-2", "los servicios arrancan", arranca),
    ("STK-3", "todos en estado healthy", servicios_sanos),
    ("STK-4", "la API responde en modo simulado", api_responde),
    ("STK-5", "la interfaz llega a la API", interfaz_llega_a_la_api),
    ("STK-6", "la tabla de casos pasa", casos_pasan),
    ("STK-7", "apagar no deja restos", baja_limpia),
]


def ejecutar():
    cumplidas, abortar = 0, False
    try:
        for i, (id_, descripcion, prueba) in enumerate(COMPROBACIONES):
            if abortar and id_ != "STK-7":
                print(f"OMITIDA {id_} {descripcion} -> sin servicios arrancados")
                continue
            try:
                ok, evidencia = prueba()
            except Exception as error:  # un error de red o de lectura es un fallo, no un cierre brusco
                ok, evidencia = False, f"error: {type(error).__name__}: {error}"[:150]
            print(f"{'PASA ' if ok else 'FALLA'} {id_} {descripcion} -> {evidencia}")
            cumplidas += 1 if ok else 0
            if id_ in ("STK-1", "STK-2") and not ok:
                abortar = True
    finally:
        compose("down")  # siempre se apaga, aunque algo falle o el usuario interrumpa con Ctrl+C
    print(f"\n{cumplidas} de {len(COMPROBACIONES)} comprobaciones cumplidas")
    return cumplidas == len(COMPROBACIONES)


if __name__ == "__main__":
    sys.exit(0 if ejecutar() else 1)
