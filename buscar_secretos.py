"""Bloque 38: busca secretos en tu repositorio y en tus imagenes de Docker.

    python buscar_secretos.py                                   # solo el repositorio
    python buscar_secretos.py copiloto-arquitectochile/api:0.2  # y ademas esa imagen
    python buscar_secretos.py imagen1:0.1 imagen2:0.1           # varias imagenes

Idea de obra: es el control de planos confidenciales antes de que la carpeta salga de la oficina.
Cinco comprobaciones. Nunca imprime un valor completo: solo sus 3 primeras letras y '***'.
IMPORTANTE: atrapa los errores comunes, no todos. No reemplaza revisar tus cambios antes de cada commit.
"""
import re
import subprocess
import sys
from pathlib import Path

CLAVE_GOOGLE = re.compile(r"AIza[0-9A-Za-z_\-]{35}")
NOMBRE_SECRETO = re.compile(r"KEY|TOKEN|SECRET|PASSWORD")
# NOMBRE=valor, con el nombre en MAYUSCULAS y que contenga KEY, TOKEN, SECRET o PASSWORD.
# En archivos de datos (yaml, json) tambien se acepta NOMBRE: valor; en prosa (README) NO, porque una
# frase como "con GEMINI_API_KEY: ademas..." no es una asignacion.
ASIGNACION = re.compile(r"\b([A-Z][A-Z0-9_]*(?:KEY|TOKEN|SECRET|PASSWORD)[A-Z0-9_]*)\s*=\s*[\"']?([^\s\"'#,;)}]+)")
ASIGNACION_DATOS = re.compile(r"\b([A-Z][A-Z0-9_]*(?:KEY|TOKEN|SECRET|PASSWORD)[A-Z0-9_]*)\s*[=:]\s*[\"']?([^\s\"'#,;)}]+)")
# En Python se exige que el valor este entre comillas, para no confundir una variable del programa con un valor
ASIGNACION_PY = re.compile(r"\b([A-Z][A-Z0-9_]*(?:KEY|TOKEN|SECRET|PASSWORD)[A-Z0-9_]*)\s*=\s*[\"']([^\"']+)[\"']")
# Variables que parecen secreto por su nombre pero son publicas: la imagen oficial de Python declara
# GPG_KEY, que es la huella PUBLICA con la que se verifica el instalador de Python.
PUBLICAS = {"GPG_KEY"}
EXTENSIONES = {".py", ".md", ".txt", ".yaml", ".yml", ".json", ".toml", ".cfg", ".ini"}
NOMBRES = {"Dockerfile", ".dockerignore", ".gitignore"}
OMITIR_CARPETAS = {".git", ".venv", ".venv-viejo", "venv", "env", "__pycache__", ".pytest_cache",
                   "vectorstore", "vectorstore_simulado", "logs", "bandeja_salida", "node_modules"}
OMITIR_ARCHIVOS = {".env"}  # el lugar LEGITIMO de los valores; otra comprobacion verifica que git lo ignore


def ocultar(valor):
    return valor[:3] + "***"


def es_referencia(valor):
    """Una referencia no es un valor: ${VAR}, $VAR, os.environ, <algo>, {algo}, o el nombre de otra variable."""
    return (valor.startswith(("$", "<", "{", "os.", "..."))
            or re.fullmatch(r"[A-Z][A-Z0-9_]*", valor) is not None)


def archivos_del_repositorio():
    for ruta in sorted(Path(".").rglob("*")):
        if not ruta.is_file() or ruta.name in OMITIR_ARCHIVOS:
            continue
        if any(parte in OMITIR_CARPETAS for parte in ruta.parts):
            continue
        if ruta.suffix in EXTENSIONES or ruta.name in NOMBRES or ruta.name.startswith("Dockerfile"):
            yield ruta


def buscar_en_archivos():
    hallazgos = []
    for ruta in archivos_del_repositorio():
        try:
            texto = ruta.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        if ruta.suffix == ".py":
            regla = ASIGNACION_PY
        elif ruta.suffix in {".yaml", ".yml", ".json"}:
            regla = ASIGNACION_DATOS
        else:
            regla = ASIGNACION
        for n, linea in enumerate(texto.splitlines(), start=1):
            for m in CLAVE_GOOGLE.finditer(linea):
                hallazgos.append(f"{ruta}:{n} clave con formato de Google {ocultar(m.group(0))}")
            for m in regla.finditer(linea):
                nombre, valor = m.group(1), m.group(2)
                if nombre in PUBLICAS or es_referencia(valor):
                    continue
                hallazgos.append(f"{ruta}:{n} valor {ocultar(valor)}")
    return hallazgos


def git(*args):
    try:
        r = subprocess.run(["git", *args], capture_output=True, text=True)
    except FileNotFoundError:
        return 127, "git no esta instalado"
    return r.returncode, r.stdout.strip()


def archivos_limpios():
    hallazgos = buscar_en_archivos()
    if hallazgos:
        return False, f"{len(hallazgos)} hallazgos: {hallazgos[:3]}"
    return True, "ningun valor con forma de secreto"


def env_ignorado():
    codigo, _ = git("check-ignore", "-q", ".env")
    return codigo == 0, ".env figura en .gitignore" if codigo == 0 else ".env NO esta en .gitignore"


def env_no_versionado():
    codigo, listado = git("ls-files", ".env")
    if codigo != 0:
        return False, "no se pudo consultar git (estas en la raiz del repositorio?)"
    return listado == "", "git no sigue el archivo .env" if listado == "" else "git SIGUE el archivo .env"


def ejemplo_sin_valores():
    ruta = Path(".env.example")
    if not ruta.exists():
        return False, "no existe .env.example"
    con_valor = []
    for linea in ruta.read_text(encoding="utf-8").splitlines():
        if linea.strip().startswith("#") or "=" not in linea:
            continue
        nombre, _, valor = linea.partition("=")
        if NOMBRE_SECRETO.search(nombre.strip().upper()) and valor.strip().strip("\"'"):
            con_valor.append(nombre.strip())
    if con_valor:
        return False, f"secretos con valor: {con_valor}"
    return True, ".env.example existe y no trae secretos"


def docker_salida(*args):
    try:
        r = subprocess.run(["docker", *args], capture_output=True, text=True)
    except FileNotFoundError:
        return 127, "docker no esta instalado"
    return r.returncode, r.stdout.strip()


def sospechosos_en(texto):
    encontrados = []
    for m in re.finditer(r"\b([A-Z][A-Z0-9_]*(?:KEY|TOKEN|SECRET|PASSWORD)[A-Z0-9_]*)=(\S+)", texto):
        if m.group(1) not in PUBLICAS and not es_referencia(m.group(2)):
            encontrados.append(ocultar(m.group(2)))
    return encontrados


def imagenes_limpias():
    imagenes = sys.argv[1:]
    if not imagenes:
        return True, "sin imagen indicada: no se reviso"
    problemas, revisadas = [], []
    for imagen in imagenes:
        c1, entorno = docker_salida("image", "inspect", "-f", "{{range .Config.Env}}{{println .}}{{end}}", imagen)
        c2, historial = docker_salida("history", "--no-trunc", "--format", "{{.CreatedBy}}", imagen)
        if c1 != 0 or c2 != 0:
            problemas.append(f"{imagen}: no se pudo inspeccionar")
            continue
        valores = sospechosos_en(entorno + "\n" + historial)
        revisadas.append(imagen)
        if valores:
            problemas.append(f"{imagen} guarda {len(valores)} valores")
    if problemas:
        return False, "; ".join(problemas)
    return True, f"{', '.join(revisadas)} no guarda valores de secretos"


COMPROBACIONES = [
    ("SEC-1", "archivos sin secretos", archivos_limpios),
    ("SEC-2", ".env ignorado por git", env_ignorado),
    ("SEC-3", ".env fuera del repositorio", env_no_versionado),
    ("SEC-4", ".env.example sin secretos", ejemplo_sin_valores),
    ("SEC-5", "imagen sin secretos", imagenes_limpias),
]


def ejecutar():
    cumplidas = 0
    for id_, descripcion, prueba in COMPROBACIONES:
        ok, evidencia = prueba()
        print(f"{'PASA ' if ok else 'FALLA'} {id_} {descripcion} -> {evidencia}")
        cumplidas += 1 if ok else 0
    print(f"\n{cumplidas} de {len(COMPROBACIONES)} comprobaciones cumplidas")
    return cumplidas == len(COMPROBACIONES)


if __name__ == "__main__":
    sys.exit(0 if ejecutar() else 1)
