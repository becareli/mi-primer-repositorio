"""Ejecuta los escenarios de extremo a extremo contra la solucion en marcha.

Uso (con la composicion levantada: docker compose up -d --wait):
    python ejecutar_escenarios.py [--destino interfaz|api] [--dos-veces]

Por defecto va por la INTERFAZ, como lo haria una persona. El destino "api" sirve para diagnosticar:
si el resultado cambia al ir directo a la API, el problema esta en la interfaz.
"""
import sys
import time

import httpx2

from escenarios import ESCENARIOS

DESTINOS = {
    "interfaz": "http://127.0.0.1:8080",
    "api": "http://127.0.0.1:8000",
}


def enviar(base, escenario, destino):
    """Hace la peticion por el camino que corresponde: cada servicio tiene su propio contrato."""
    if escenario["tipo"] == "consulta":
        if destino == "interfaz":
            return httpx2.get(base + "/preguntar", params={"texto": escenario["pregunta"]}, timeout=30)
        return httpx2.post(base + "/consultas", json={"pregunta": escenario["pregunta"]}, timeout=30)
    c = escenario["calculo"]
    if destino == "interfaz":
        return httpx2.get(base + "/calcular", params=c, timeout=30)
    return httpx2.post(base + "/precalificaciones", json={"sectores": [c]}, timeout=30)


def evaluar(escenario, respuesta):
    """Devuelve los motivos por los que NO se cumple (lista vacia: se cumple). Nunca lanza."""
    motivos = []
    if respuesta.status_code != escenario["estado"]:
        motivos.append(f"estado {respuesta.status_code}, se esperaba {escenario['estado']}")
    texto = respuesta.text
    for esperado in escenario["contiene"]:
        if esperado not in texto:
            motivos.append(f"falta {esperado!r}")
    for prohibido in escenario.get("no_contiene", []):
        if prohibido in texto:
            motivos.append(f"no debia aparecer {prohibido!r}")
    if "con_fuentes" in escenario:
        try:
            citadas = len(respuesta.json().get("fuentes") or [])
        except ValueError:
            citadas = None
        if citadas is None or (citadas > 0) != escenario["con_fuentes"]:
            motivos.append(f"cito {citadas} fuente(s), se esperaba "
                           f"{'al menos una' if escenario['con_fuentes'] else 'ninguna'}")
    return motivos


def correr(destino="interfaz"):
    """Ejecuta todos los escenarios y devuelve un resultado por cada uno (nunca se detiene)."""
    base = DESTINOS[destino]
    resultados = []
    for e in ESCENARIOS:
        inicio = time.perf_counter()
        try:
            respuesta = enviar(base, e, destino)
            motivos, estado = evaluar(e, respuesta), respuesta.status_code
        except httpx2.HTTPError as error:
            motivos, estado = [f"sin respuesta: {type(error).__name__}"], 0
        ms = round((time.perf_counter() - inicio) * 1000)
        resultados.append({"id": e["id"], "categoria": e["categoria"], "estado": estado, "ms": ms,
                           "motivos": motivos, "descripcion": e["descripcion"]})
    return resultados


def imprimir(resultados):
    for r in resultados:
        marca = "PASA " if not r["motivos"] else "FALLA"
        print(f"{marca} {r['id']} {r['categoria']:<16} {r['estado']:>3} {r['ms']:>4} ms {r['descripcion']}")
        for motivo in r["motivos"]:
            print(f"      -> {motivo}")
    cumplidos = sum(1 for r in resultados if not r["motivos"])
    print(f"\n{cumplidos} de {len(resultados)} escenarios cumplidos")
    return cumplidos == len(resultados)


def firma(resultados):
    """Lo que debe repetirse igual entre dos corridas: estado y motivos (los milisegundos no)."""
    return [(r["id"], r["estado"], tuple(r["motivos"])) for r in resultados]


if __name__ == "__main__":
    destino = "interfaz"
    if "--destino" in sys.argv:
        destino = sys.argv[sys.argv.index("--destino") + 1]
    primera = correr(destino)
    todo_bien = imprimir(primera)
    if "--dos-veces" in sys.argv:
        igual = firma(primera) == firma(correr(destino))
        print("Segunda corrida:", "mismos resultados" if igual else "RESULTADOS DISTINTOS")
        todo_bien = todo_bien and igual
    sys.exit(0 if todo_bien else 1)
