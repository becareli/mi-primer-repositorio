"""Verifica que el README no mienta: ocho reglas contra el repositorio real.

Uso:
    python verificar_readme.py                 # revisa README.md
    python verificar_readme.py OTRO.md         # revisa otro archivo

Termina con codigo 0 solo si se cumplen las ocho reglas.
"""
import re
import subprocess
import sys
import textwrap
from pathlib import Path

import buscar_secretos
from contar_friccion import normal, secciones

RAIZ = Path(__file__).resolve().parent
README = RAIZ / "README.md"

# clave -> palabra que debe aparecer en el titulo (sin tildes ni mayusculas)
SECCIONES = {
    "requisitos": "Requisitos",
    "instalacion": "Instalación",
    "configuracion": "Configuración",
    "arrancar": "Cómo arrancar",
    "comprobar": "Cómo comprobar",
    "pruebas": "Pruebas",
    "decisiones": "Decisiones",
    "limitaciones": "Limitaciones",
    "estructura": "Estructura",
    "problemas": "Problemas frecuentes",
}
MODULOS = ("pytest", "venv", "uvicorn")
# Rutas que el README nombra y que no viven en git: se crean al usar el proyecto.
PERMITIDAS = (".env", ".venv", "logs", "bandeja_salida", "vectorstore", "vectorstore_simulado")
EXTENSIONES = (".py", ".md", ".yaml", ".yml", ".txt", ".json", ".png", ".pdf")


def cuerpo_de(texto, clave):
    """Cuerpo de la primera seccion cuyo titulo contiene la palabra de la clave."""
    buscada = normal(SECCIONES[clave]).split()[-1] if clave in ("arrancar", "comprobar") else normal(SECCIONES[clave]).split()[0]
    for titulo, cuerpo in secciones(texto).items():
        if buscada in titulo:
            return cuerpo
    return ""


def candidatos(texto):
    """Lineas de los bloques de codigo, mas lo que va entre comillas invertidas fuera de ellos."""
    partes = texto.split("```")
    resultado = []
    for i, parte in enumerate(partes):
        if i % 2 == 1:
            resultado += [x.strip() for x in parte.splitlines()[1:] if x.strip()]
        else:
            resultado += [x.strip() for x in re.findall(r"`([^`\n]+)`", parte)]
    limpios = []
    for c in resultado:
        if c.startswith("#"):
            continue
        c = c.split("  #")[0].strip()
        limpios.append(c)
    return limpios


def _existe(ruta):
    ruta = ruta.replace("\\", "/").rstrip("/")
    return ruta in PERMITIDAS or (RAIZ / ruta).exists()


def secciones_presentes(texto):
    titulos = list(secciones(texto))
    faltan = [nombre for nombre in SECCIONES.values() if not any(normal(nombre) in t for t in titulos)]
    if faltan:
        return False, "falta: " + ", ".join(faltan)
    return True, f"{len(SECCIONES)} secciones presentes"


def variables(texto):
    en_ejemplo = set(re.findall(r"^([A-Z][A-Z0-9_]+)=", (RAIZ / ".env.example").read_text(encoding="utf-8"), flags=re.M))
    en_codigo = set()
    for archivo in sorted((RAIZ / "servicio").glob("*.py")):
        en_codigo |= set(re.findall(r'os\.environ\.get\("([A-Z][A-Z0-9_]+)"', archivo.read_text(encoding="utf-8")))
    cuerpo = cuerpo_de(texto, "configuracion")
    for nombre in sorted(en_ejemplo | en_codigo):
        if nombre not in en_ejemplo:
            return False, f"{nombre} se lee en el codigo y no esta en .env.example"
        if nombre not in en_codigo:
            return False, f"{nombre} esta en .env.example y el codigo no la lee"
        lineas = [x for x in cuerpo.splitlines() if f"`{nombre}`" in x]
        if not lineas:
            return False, f"{nombre} no esta documentada en Configuracion"
        if not any("(secreto)" in x or "(configuración)" in x for x in lineas):
            return False, f"{nombre} no dice si es (secreto) o (configuración)"
    return True, f"{len(en_ejemplo)} variables, todas documentadas"


def comandos_validos(texto):
    vistos = 0
    for c in candidatos(texto):
        m = re.match(r"python(?:3)? -m (\w+)", c)
        if m:
            vistos += 1
            if m.group(1) not in MODULOS:
                return False, f"modulo desconocido: {m.group(1)}"
            continue
        m = re.match(r"python(?:3)? (\S+\.py)", c)
        if m:
            vistos += 1
            if not _existe(m.group(1)):
                return False, f"no existe {m.group(1).replace(chr(92), '/')}"
            continue
        m = re.match(r"(?:cp|copy) (\S+) \S+", c)
        if m:
            vistos += 1
            if not _existe(m.group(1)):
                return False, f"no existe {m.group(1)}"
            continue
        m = re.match(r"pip install -r (\S+)", c)
        if m:
            vistos += 1
            if not _existe(m.group(1)):
                return False, f"no existe {m.group(1)}"
    if vistos == 0:
        return False, "el README no trae ningun comando que revisar"
    return True, f"{vistos} comandos apuntan a archivos que existen"


def rutas_validas(texto):
    sin_bloques = "".join(texto.split("```")[::2])
    rutas = []
    for c in re.findall(r"`([^`\n]+)`", sin_bloques):
        if " " in c or "://" in c or ":" in c or c.startswith("/") or "*" in c or "<" in c:
            continue
        if re.fullmatch(r"\.\w+", c) and c not in PERMITIDAS:  # una extension suelta (.md), no un archivo
            continue
        if not re.fullmatch(r"[\w.\-]+(?:[/\\][\w.\-]+)*[/\\]?", c):
            continue
        if "/" in c or "\\" in c or c.lower().endswith(EXTENSIONES):
            rutas.append(c)
    if not rutas:
        return False, "el README no cita ninguna ruta"
    for r in rutas:
        if not _existe(r):
            return False, f"{r.replace(chr(92), '/')} no existe"
    return True, f"{len(set(rutas))} rutas citadas, todas existen"


def puertos(texto):
    compose = (RAIZ / "compose.yaml").read_text(encoding="utf-8")
    de_compose = set(re.findall(r'"127\.0\.0\.1:(\d+):\d+"', compose))
    del_readme = set(re.findall(r"127\.0\.0\.1:(\d+)", texto))
    for p in sorted(del_readme - de_compose):
        return False, f"el README usa {p} y compose.yaml no"
    for p in sorted(de_compose - del_readme):
        return False, f"el puerto {p} de compose.yaml no esta en el README"
    return True, "puertos del README: " + ", ".join(sorted(del_readme))


def sin_secretos(texto):
    problemas = []
    for n, linea in enumerate(texto.splitlines(), 1):
        if buscar_secretos.CLAVE_GOOGLE.search(linea):
            problemas.append(f"linea {n}: clave")
        for m in buscar_secretos.ASIGNACION.finditer(linea):
            if m.group(2).strip("\"'") not in ("", "...", "xxx"):
                problemas.append(f"linea {n}: valor de secreto")
    if problemas:
        return False, "; ".join(problemas[:3])
    return True, "ninguna clave ni valor de secreto"


def version_de_python(texto):
    imagen = re.search(r"^FROM python:(\d+\.\d+)", (RAIZ / "Dockerfile").read_text(encoding="utf-8"), flags=re.M)
    dice = set(re.findall(r"Python (\d+\.\d+)", texto))
    if not imagen:
        return False, "el Dockerfile no declara una version de Python"
    if dice != {imagen.group(1)}:
        return False, f"la imagen usa {imagen.group(1)}; el README dice {', '.join(sorted(dice)) or 'nada'}"
    return True, f"el README y la imagen coinciden: Python {imagen.group(1)}"


def pruebas_ejecutan(texto):
    if "python -m pytest -q" not in texto:
        return False, "el README no trae el comando python -m pytest -q"
    r = subprocess.run([sys.executable, "-m", "pytest", "-q"], cwd=RAIZ, capture_output=True,
                       text=True, encoding="utf-8", errors="replace")
    ultima = [x for x in (r.stdout + r.stderr).splitlines() if x.strip()]
    if r.returncode != 0:
        return False, f"pytest termina con {r.returncode}: {ultima[-1] if ultima else ''}"
    return True, "el comando de pruebas del README termina bien"


REGLAS = (
    ("README-1", "secciones", secciones_presentes),
    ("README-2", "variables", variables),
    ("README-3", "comandos", comandos_validos),
    ("README-4", "rutas", rutas_validas),
    ("README-5", "puertos", puertos),
    ("README-6", "secretos", sin_secretos),
    ("README-7", "version de Python", version_de_python),
    ("README-8", "pruebas", pruebas_ejecutan),
)


def main(argumentos):
    ruta = Path(argumentos[0]) if argumentos else README
    texto = ruta.read_text(encoding="utf-8")
    cumplidas = 0
    for id_, nombre, regla in REGLAS:
        ok, evidencia = regla(texto)
        cumplidas += ok
        linea = f"{'PASA ' if ok else 'FALLA'} {id_} {nombre} -> {evidencia}"
        print(textwrap.fill(linea, 70, subsequent_indent="  "))
    print(f"\n{cumplidas} de {len(REGLAS)} comprobaciones cumplidas")
    return 0 if cumplidas == len(REGLAS) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
