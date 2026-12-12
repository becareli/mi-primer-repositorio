"""Genera docs/registro_ejecucion.md con la evidencia de una corrida (Bloque 41).

Idea de obra: es el "acta de la prueba de carga". Lo que una maquina puede medir (fecha, version del
codigo, cifras, resultado de cada escenario) lo escribe el script; lo que requiere criterio (que se
observo, que no se probo, cual es el siguiente paso) lo escribe una persona, debajo de la marca de fin.

Uso (con la composicion levantada y el codigo confirmado en git):   python registrar_ejecucion.py
Escribe solo la zona automatica (entre AUTO: INICIO y AUTO: FIN); lo que escribas fuera se conserva.
"""
import datetime
import json
import platform
import re
import subprocess
import sys
from pathlib import Path

import httpx2

import ejecutar_escenarios as ee
from buscar_secretos import ASIGNACION, CLAVE_GOOGLE
from escenarios import ESCENARIOS

REGISTRO = Path("docs/registro_ejecucion.md")
BITACORA = Path("docs/bitacora_ajustes.md")
INICIO = "<!-- AUTO: INICIO -->"
FIN = "<!-- AUTO: FIN -->"

# Lo declaras tu. Cada pieza es "real", "simulado" o "respaldo". El MODELO no va aqui: lo informa la API.
COMPONENTES = [
    ("Interfaz web (panel de pruebas)", "real", "contenedor copiloto-arquitectochile/interfaz"),
    ("API del copiloto", "real", "contenedor copiloto-arquitectochile/api"),
    ("Calculadora de carga de ocupación", "real", "Python con la tabla del Art. 4.2.4 de la OGUC"),
    ("Filtro anti-inyección", "real", "patrones de src/logging_rag.py"),
    ("Aprobación del arquitecto", "real", "grafo de LangGraph en memoria (se pierde al reiniciar)"),
    ("Recuperación de normas", "simulado", "índice Chroma con embeddings simulados: no entienden significado"),
]
DETALLE_MODELO = {
    "simulado": "ModeloSimulado, sin red ni clave",
    "respaldo": "ModeloRespaldo, porque el modelo real no está disponible",
    "real": "modelo real de Gemini",
    "ninguno": "ningún modelo disponible",
}
PARTE_MANUAL = """### Qué se observó

[COMPLETAR] Lo que viste al ejecutar y que las cifras no dicen.

### Qué no se probó

[COMPLETAR] Lo que esta ejecución no demuestra, en una o dos frases.

### Siguiente paso

[COMPLETAR] Una sola acción concreta para la próxima iteración.
"""


def comando(*args):
    try:
        r = subprocess.run(args, capture_output=True, text=True, encoding="utf-8", errors="replace")
    except OSError:
        return 127, ""
    return r.returncode, (r.stdout + r.stderr).strip()


def commit_del_codigo():
    codigo, hash_corto = comando("git", "rev-parse", "--short", "HEAD")
    if codigo != 0:
        return "sin repositorio git"
    # el propio registro cambia en cada ejecucion: no cuenta como "cambio en el codigo"
    _, cambios = comando("git", "status", "--porcelain", "--", ".", f":(exclude){REGISTRO.as_posix()}")
    return f"{hash_corto} ({'con cambios sin confirmar' if cambios else 'sin cambios'})"


def imagenes():
    codigo, texto = comando("docker", "compose", "ps", "--format", "json")
    if codigo != 0 or not texto:
        return "sin datos de Docker"
    try:
        datos = json.loads(texto)
        filas = datos if isinstance(datos, list) else [datos]
    except json.JSONDecodeError:  # versiones de Docker Compose que escriben un JSON por linea
        filas = [json.loads(ln) for ln in texto.splitlines() if ln.startswith("{")]
    return ", ".join(f"{f['Image']} ({f.get('Health') or f.get('State')})" for f in filas) or "sin contenedores"


def pruebas():
    _, texto = comando(sys.executable, "-m", "pytest", "tests", "-q", "-p", "no:cacheprovider")
    pasan, fallan = re.search(r"(\d+) passed", texto), re.search(r"(\d+) failed", texto)
    return int(pasan.group(1)) if pasan else 0, int(fallan.group(1)) if fallan else 0


def iteraciones():
    if not BITACORA.exists():
        return 0, 0
    filas = [ln for ln in BITACORA.read_text(encoding="utf-8").splitlines()
             if ln.startswith("| ") and ln[2:3].isdigit()]
    return len(filas), sum(1 for ln in filas if "| conservar |" in ln)


def modelo_activo():
    """Pregunta a la API que modelo atiende: no lo declara el script, lo declara el servicio."""
    try:
        return httpx2.get(ee.DESTINOS["api"] + "/salud", timeout=5).json().get("modelo_activo", "desconocido")
    except (httpx2.HTTPError, ValueError):
        return "desconocido"


def zona_automatica():
    resultados = ee.correr("interfaz")
    cumplidos = sum(1 for r in resultados if not r["motivos"])
    pasan, fallan = pruebas()
    hechas, conservadas = iteraciones()
    ahora = datetime.datetime.now(datetime.timezone.utc)
    modelo = modelo_activo()
    filas = COMPONENTES + [("Modelo", modelo, DETALLE_MODELO.get(modelo, "no se pudo consultar"))]
    lineas = [
        "## Ejecución", "",
        "| Campo | Valor |", "|---|---|",
        f"| Fecha (UTC) | {ahora:%Y-%m-%d %H:%M:%S} |",
        f"| Commit del código | {commit_del_codigo()} |",
        f"| Python | {platform.python_version()} |",
        f"| Imágenes | {imagenes()} |", "",
        "## Componentes", "",
        "| Componente | Modo | Detalle |", "|---|---|---|",
    ]
    lineas += [f"| {c} | {m} | {d} |" for c, m, d in filas]
    lineas += [
        "", "## Resultados", "",
        f"- Escenarios: {cumplidos} de {len(resultados)} cumplidos (por la interfaz).",
        f"- Pruebas automáticas: {pasan} pasan, {fallan} fallan.",
        f"- Ajustes: {hechas} iteraciones, {conservadas} conservadas (ver docs/bitacora_ajustes.md).", "",
        "| Escenario | Categoría | Resultado |", "|---|---|---|",
    ]
    for r in resultados:
        veredicto = "pasa" if not r["motivos"] else "; ".join(r["motivos"]).replace("|", "/")
        lineas.append(f"| {r['id']} | {r['categoria']} | {veredicto} |")
    return "\n".join(lineas)


def con_forma_de_secreto(texto):
    return bool(CLAVE_GOOGLE.search(texto) or ASIGNACION.search(texto))


def armar(zona, previo):
    """Si el archivo ya existe y tiene las marcas, reemplaza SOLO lo que hay entre ellas."""
    if previo and INICIO in previo and FIN in previo:
        antes, _, resto = previo.partition(INICIO)
        _, _, despues = resto.partition(FIN)
        return f"{antes}{INICIO}\n{zona}\n{FIN}{despues}"
    return f"# Registro de ejecución\n\n{INICIO}\n{zona}\n{FIN}\n\n{PARTE_MANUAL}"


def main():
    try:
        httpx2.get(ee.DESTINOS["interfaz"] + "/salud", timeout=5)
    except httpx2.HTTPError:
        print("La solución no responde: ejecuta docker compose up -d --wait")
        return 1
    zona = zona_automatica()
    previo = REGISTRO.read_text(encoding="utf-8") if REGISTRO.exists() else ""
    texto = armar(zona, previo)
    if con_forma_de_secreto(texto):
        print("El registro tiene forma de secreto: no se escribió.")
        return 1
    REGISTRO.parent.mkdir(exist_ok=True)
    REGISTRO.write_text(texto, encoding="utf-8")
    print(f"Registro escrito en {REGISTRO}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
