"""Cuenta las fricciones del diario por seccion del README.

Uso:
    python contar_friccion.py
    python contar_friccion.py --readme README.md

Con --readme comprueba que el README tenga cada seccion que el diario pide.
"""
import re
import sys
import unicodedata
from collections import Counter
from pathlib import Path

DIARIO = Path("docs/diario_de_friccion.md")


def normal(texto):
    """Minusculas y sin tildes, para comparar titulos sin que importen."""
    base = unicodedata.normalize("NFKD", texto).casefold()
    return "".join(c for c in base if not unicodedata.combining(c))


def secciones(texto):
    """Devuelve {titulo normalizado: cuerpo} de los encabezados # a ###."""
    partes = re.split(r"^(#{1,3}) +(.+)$", texto, flags=re.M)
    resultado = {}
    for i in range(1, len(partes), 3):
        resultado[normal(partes[i + 1]).strip()] = partes[i + 2]
    return resultado


def leer_diario(ruta=DIARIO):
    """Devuelve la seccion (ultima celda) de cada fila numerada de la tabla.

    Una fila vale si tiene exactamente 4 celdas y la primera es un numero:
    por eso una celda con una barra vertical dentro rompe la fila.
    """
    filas = []
    for linea in Path(ruta).read_text(encoding="utf-8").splitlines():
        celdas = [c.strip() for c in linea.strip().strip("|").split("|")]
        if len(celdas) == 4 and celdas[0].isdigit():
            filas.append(celdas[3])
    return filas


def falta_en(readme, seccion):
    """True si el README no tiene la seccion que el diario pidio."""
    clave = normal(seccion).strip()
    partes = secciones(readme)
    if clave == "descripcion":
        # La descripcion no lleva titulo propio: son las primeras lineas bajo el titulo del proyecto.
        primero = next(iter(partes.values()), "")
        lineas = [x for x in primero.splitlines() if x.strip()]
        return len(lineas) < 3
    return not any(clave in titulo for titulo in partes)


def main(argumentos):
    filas = leer_diario()
    cuentas = Counter(filas)
    print("Fricciones por seccion del README")
    for nombre, n in sorted(cuentas.items()):
        print(f"  {nombre:<22} {n}")
    print(f"{len(filas)} fricciones en {len(cuentas)} secciones")
    if "--readme" in argumentos:
        ruta = argumentos[argumentos.index("--readme") + 1]
        texto = Path(ruta).read_text(encoding="utf-8")
        faltan = [s for s in cuentas if falta_en(texto, s)]
        for s in faltan:
            print(f"FALTA la seccion {s}")
        if faltan:
            return 1
        print(f"{ruta} tiene las {len(cuentas)} secciones del diario")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
