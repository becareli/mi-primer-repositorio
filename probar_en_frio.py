"""Prueba en frio: sigue el README como una persona nueva, sobre un clon limpio.

Uso:
    python probar_en_frio.py

Clona el repositorio (solo llega lo que esta guardado en git), ejecuta los comandos que el README da
para instalar, probar y arrancar, y hace una consulta. Detiene antes la solucion de Docker si la tienes
levantada: el puerto 8000 debe estar libre.

Idea de obra: es recibir la obra con los planos que realmente se entregaron, no con los que tenias en
tu escritorio.
"""
import json
import os
import socket
import subprocess
import sys
import tempfile
import textwrap
import time
import urllib.request
from pathlib import Path

from verificar_readme import cuerpo_de

RAIZ = Path(__file__).resolve().parent
WINDOWS = os.name == "nt"
PUERTO = 8000
PREGUNTA = "¿Cuándo es obligatorio el informe favorable del revisor independiente?"
ESPERA_INSTALACION = 1500  # segundos: instalar las dependencias tarda


def lineas_de_codigo(texto, clave, contiene=None):
    """Lineas de los bloques de codigo de una seccion, sin comentarios, filtradas por una palabra."""
    resultado = []
    for bloque in cuerpo_de(texto, clave).split("```")[1::2]:
        for linea in bloque.splitlines()[1:]:
            linea = linea.split("  #")[0].strip()
            if linea and (contiene is None or contiene in linea):
                resultado.append(linea)
    return resultado


def ejecutar(orden, carpeta, entorno, espera=ESPERA_INSTALACION):
    r = subprocess.run(orden, shell=True, cwd=carpeta, env=entorno, capture_output=True, text=True,
                       encoding="utf-8", errors="replace", timeout=espera)
    salida = [x for x in (r.stdout + r.stderr).splitlines() if x.strip()]
    return r.returncode, (salida[-1][:110] if salida else "")


def carpeta_scripts(venv):
    """Donde el entorno virtual deja pip y python."""
    return venv / ("Scripts" if WINDOWS else "bin")


def detener(proceso):
    """Cierra el servicio y todo lo que arranco para dejarlo en marcha."""
    if WINDOWS:
        subprocess.run(["taskkill", "/F", "/T", "/PID", str(proceso.pid)], capture_output=True)
    else:
        proceso.terminate()
    proceso.wait()


def puerto_libre():
    with socket.socket() as s:
        return s.connect_ex(("127.0.0.1", PUERTO)) != 0


def pedir(ruta, cuerpo=None):
    datos = json.dumps(cuerpo).encode() if cuerpo else None
    peticion = urllib.request.Request(f"http://127.0.0.1:{PUERTO}{ruta}", data=datos,
                                      headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(peticion, timeout=30) as r:
        return json.load(r)


def esperar_salud():
    for _ in range(60):
        try:
            return pedir("/salud")
        except OSError:
            time.sleep(0.5)
    return None


def paso(resultados, id_, nombre, ok, evidencia):
    resultados.append((id_, nombre, ok, evidencia))
    linea = f"{'PASA ' if ok else 'FALLA'} {id_} {nombre} -> {evidencia}"
    print(textwrap.fill(linea, 70, subsequent_indent="  "), flush=True)
    return ok


def recorrido(resultados, origen):
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        clon = Path(tmp) / "proyecto"
        r = subprocess.run(["git", "clone", "--quiet", str(origen), str(clon)], capture_output=True,
                           text=True, encoding="utf-8", errors="replace")
        archivos = subprocess.run(["git", "ls-files"], cwd=clon, capture_output=True, text=True,
                                  encoding="utf-8", errors="replace").stdout.split()
        if not paso(resultados, "FRIO-1", "clon limpio", r.returncode == 0 and bool(archivos),
                    f"{len(archivos)} archivos llegan desde git"):
            return
        # Se lee el README del CLON, no el de tu carpeta de trabajo: asi se ve lo que de verdad llega.
        texto = (clon / "README.md").read_text(encoding="utf-8")
        entorno = dict(os.environ)
        scripts = carpeta_scripts(clon / ".venv")
        entorno["PATH"] = f"{scripts}{os.pathsep}{entorno['PATH']}"
        for variable in ("PYTHONPATH", "VIRTUAL_ENV", "GEMINI_API_KEY", "SERVICIO_SIMULADO", "MODELO"):
            entorno.pop(variable, None)
        entorno["PYTHONUTF8"] = "1"

        pasos = [x for x in lineas_de_codigo(texto, "instalacion") if x.startswith(("python -m venv", "pip install"))]
        pasos += [x for x in lineas_de_codigo(texto, "configuracion") if x.startswith("copy " if WINDOWS else "cp ")]
        if not pasos:
            paso(resultados, "FRIO-2", "instalacion", False, "el README no trae comandos de instalacion")
            return
        for orden in pasos:
            codigo, ultima = ejecutar(orden, clon, entorno)
            if codigo != 0:
                paso(resultados, "FRIO-2", "instalacion", False, f"'{orden}' termina con {codigo}: {ultima}")
                return
        paso(resultados, "FRIO-2", "instalacion", True, f"{len(pasos)} comandos del README terminaron bien")

        prueba = lineas_de_codigo(texto, "pruebas", "pytest")
        if not prueba:
            paso(resultados, "FRIO-3", "pruebas", False, "el README no dice como correr las pruebas")
            return
        codigo, ultima = ejecutar(prueba[0], clon, entorno)
        paso(resultados, "FRIO-3", "pruebas", codigo == 0, ultima)

        arranque = lineas_de_codigo(texto, "arrancar", "uvicorn")
        if not arranque:
            paso(resultados, "FRIO-4", "arranque", False, "el README no dice como arrancar sin Docker")
            return
        if not puerto_libre():
            paso(resultados, "FRIO-4", "arranque", False,
                 f"el puerto {PUERTO} esta ocupado; ejecuta 'docker compose down' y repite")
            return
        orden = arranque[0] if WINDOWS else "exec " + arranque[0]
        servidor = subprocess.Popen(orden, shell=True, cwd=clon, env=entorno,
                                    stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        try:
            salud = esperar_salud()
            if not paso(resultados, "FRIO-4", "arranque", salud is not None,
                        f"/salud responde {salud}" if salud else "el servicio no respondio en 30 segundos"):
                return
            try:
                r = pedir("/consultas", {"pregunta": PREGUNTA})
                ok = r.get("estado") in ("borrador_pendiente", "derivado_al_arquitecto") and str(r.get("trace_id", "")).startswith("trace-")
                evidencia = f"estado: {r.get('estado')}, folio: {r.get('trace_id')}"
            except OSError as e:
                ok, evidencia = False, f"la consulta fallo: {e}"
            paso(resultados, "FRIO-5", "consulta", ok, evidencia)
        finally:
            detener(servidor)


def main(argumentos):
    origen = Path(argumentos[0]).resolve() if argumentos else RAIZ
    resultados = []
    recorrido(resultados, origen)
    cumplidas = sum(ok for _, _, ok, _ in resultados)
    print(f"\n{cumplidas} de {max(len(resultados), 5)} pasos cumplidos")
    return 0 if cumplidas == 5 else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
