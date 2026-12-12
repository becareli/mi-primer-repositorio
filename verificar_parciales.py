"""Verifica las pruebas parciales de cada componente y su plan (Bloque 39).

Lee docs/pruebas_parciales.md (tabla de 7 columnas: Componente | Entrada | Salida | Doble |
Archivo | Defecto introducido | Detectado) y comprueba 5 cosas:
  PAR-1 el plan tiene >= 4 componentes con sus 5 primeras columnas llenas y sus archivos existen
  PAR-2 cada archivo tiene >= 3 pruebas y una cuyo nombre empieza con test_contrato
  PAR-3 las pruebas estan aisladas: sin red, sin clave real, sin contenedores ni HTTP real
  PAR-4 cada archivo pasa con pytest
  PAR-5 cada defecto anotado fue detectado (columna Detectado = si)

Uso (desde la raiz del repositorio, con el entorno activado):   python verificar_parciales.py
"""
import os
import re
import subprocess
import sys

PLAN = os.path.join("docs", "pruebas_parciales.md")
PROHIBIDOS = [
    (r"^\s*(import|from)\s+(httpx|requests|socket|urllib|subprocess)\b", "usa la red o procesos"),
    (r"docker", "menciona contenedores"),
    (r"TestClient", "usa el cliente HTTP de la API"),
    (r"servicio\.main", "arranca la API completa"),
    (r"os\.environ|os\.getenv|dotenv", "lee el entorno real (usa monkeypatch)"),
]


def leer_plan():
    if not os.path.isfile(PLAN):
        return None
    filas = []
    for linea in open(PLAN, encoding="utf-8"):
        if not linea.strip().startswith("|"):
            continue
        celdas = [c.strip() for c in linea.strip().strip("|").split("|")]
        if len(celdas) != 7 or set("".join(celdas)) <= set("-: "):
            continue
        if celdas[0].lower() == "componente":
            continue
        filas.append(celdas)
    return filas


def resultado(codigo, ok, detalle):
    print(f"{codigo} {'OK ' if ok else 'FALLA'} {detalle}")
    return ok


def main():
    filas = leer_plan()
    if filas is None:
        print(f"No existe {PLAN}")
        sys.exit(1)
    archivos = [f[4] for f in filas]
    r = []

    llenas = all(all(c for c in f[:5]) for f in filas)
    existen = [a for a in archivos if not os.path.isfile(a)]
    r.append(resultado("PAR-1", len(filas) >= 4 and llenas and not existen,
                       f"{len(filas)} componentes en el plan" + (f"; faltan archivos: {existen}" if existen else "")))
    if existen:
        archivos = [a for a in archivos if os.path.isfile(a)]

    malos = []
    for a in archivos:
        texto = open(a, encoding="utf-8").read()
        nombres = re.findall(r"^(?:async\s+)?def (test_\w+)", texto, re.M)
        if len(nombres) < 3 or not any(n.startswith("test_contrato") for n in nombres):
            malos.append(os.path.basename(a))
    r.append(resultado("PAR-2", not malos, "cada archivo con >= 3 pruebas y una test_contrato" + (f"; revisar: {malos}" if malos else "")))

    sucios = []
    for a in archivos:
        texto = open(a, encoding="utf-8").read()
        for patron, motivo in PROHIBIDOS:
            if re.search(patron, texto, re.M | re.I):
                sucios.append(f"{os.path.basename(a)} ({motivo})")
    r.append(resultado("PAR-3", not sucios, "pruebas aisladas" + (f"; revisar: {sucios}" if sucios else "")))

    rojos = []
    entorno = dict(os.environ, SERVICIO_SIMULADO="1")
    for a in archivos:
        p = subprocess.run([sys.executable, "-m", "pytest", a, "-q", "-p", "no:cacheprovider"], capture_output=True, text=True, env=entorno)
        if p.returncode != 0:
            rojos.append(os.path.basename(a))
    r.append(resultado("PAR-4", not rojos and bool(archivos), "pytest pasa en cada archivo" + (f"; fallan: {rojos}" if rojos else "")))

    sin = [f[0] for f in filas if f[6].strip().lower() not in ("si", "sí")]
    r.append(resultado("PAR-5", not sin and bool(filas), "cada defecto introducido fue detectado" + (f"; sin detectar: {sin}" if sin else "")))

    print(f"\nResultado: {sum(r)} de 5")
    sys.exit(0 if all(r) else 1)


if __name__ == "__main__":
    main()
