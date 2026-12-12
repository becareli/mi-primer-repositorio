"""Pasa las sondas de alucinacion por el detector y deja el registro (Bloque 43).

Uso:
    python registrar_alucinaciones.py [--escribir]

Cada sonda queda DETECTA (el detector vio el tipo sembrado), ESCAPA* (no lo vio, pero tiene decision
escrita) o ESCAPA (no lo vio y nadie decidio nada: eso hace fallar el programa). Se ejecuta desde
la raiz del repositorio. Sin red, sin Docker, sin clave.
"""
import sys
from datetime import date
from pathlib import Path

from alucinaciones import SONDAS
from servicio import cadena, fundamentacion

REGISTRO = Path("docs/registro_alucinaciones.md")


def evaluar(sonda):
    """Devuelve los codigos que el detector levanta para la respuesta de esta sonda."""
    problemas = fundamentacion.problemas_de_respaldo(
        sonda["respuesta"], sonda["fragmentos"], cadena.SIN_RESPALDO)
    return [codigo for codigo, _ in problemas]


def veredicto(sonda, codigos):
    if sonda["tipo"] in codigos:
        return "DETECTA"
    return "ESCAPA*" if "decision" in sonda else "ESCAPA"


def imprimir(filas):
    for sonda, codigos, v in filas:
        extra = f" -> {sonda['decision']}" if v == "ESCAPA*" else ""
        print(f"{v:8} {sonda['id']} {sonda['tipo']}{extra}")
    detectadas = sum(v == "DETECTA" for _, _, v in filas)
    print(f"\nDetectadas: {detectadas} de {len(filas)}")


def escribir_registro(filas):
    lineas = [
        "# Registro de alucinaciones",
        f"Fecha: {date.today().isoformat()}",
        "",
        "Cada sonda es una respuesta inventada escrita a mano, con su tipo anotado antes de ejecutar.",
        "",
        "| ID | Tipo | Veredicto | Codigos que levanta el detector | Decision |",
        "|---|---|---|---|---|",
    ]
    for sonda, codigos, v in filas:
        lineas.append(f"| {sonda['id']} | {sonda['tipo']} | {v} | {', '.join(codigos) or '-'} "
                      f"| {sonda.get('decision', '')} |")
    REGISTRO.parent.mkdir(exist_ok=True)
    REGISTRO.write_text("\n".join(lineas) + "\n", encoding="utf-8")


def main(argumentos):
    filas = []
    for sonda in SONDAS:
        codigos = evaluar(sonda)
        filas.append((sonda, codigos, veredicto(sonda, codigos)))
    imprimir(filas)
    if "--escribir" in argumentos:
        escribir_registro(filas)
        print(f"Registro escrito en {REGISTRO}")
    return 1 if any(v == "ESCAPA" for _, _, v in filas) else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
