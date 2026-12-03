"""Bloque 37: comprueba las reglas del Dockerfile SIN construirlo.

    python verificar_dockerfile.py                      # revisa ./Dockerfile
    python verificar_dockerfile.py interfaz/Dockerfile  # revisa el de otro servicio

El .dockerignore se busca JUNTO al Dockerfile revisado: cada imagen se construye desde su carpeta
y cada carpeta de construccion necesita el suyo (Bloque 38).

Idea de obra: es el revisor que lee los planos (el Dockerfile) antes de que empiece la
obra (docker build). Encuentra errores baratos de corregir, sin gastar minutos de construcción.
"""
import os
import re
import sys

SECRETOS = re.compile(r"KEY|TOKEN|SECRET|PASSWORD", re.IGNORECASE)
IGNORAR_MINIMO = (".env", ".git", ".venv")


def leer(ruta):
    try:
        with open(ruta, encoding="utf-8") as archivo:
            return archivo.read()
    except FileNotFoundError:
        return None


def instrucciones(texto):
    """Devuelve [(INSTRUCCION, argumentos)]: une las líneas con barra invertida y quita comentarios."""
    unido = re.sub(r"\\[ \t]*\r?\n", " ", texto)
    resultado = []
    for linea in unido.splitlines():
        linea = linea.strip()
        if linea and not linea.startswith("#"):
            nombre, _, resto = linea.partition(" ")
            resultado.append((nombre.upper(), resto.strip()))
    return resultado


# --- Las siete reglas. Cada una devuelve (se_cumplio, evidencia) ----------------------------
def base_fija(ins, _carpeta="."):
    desde = [resto for nombre, resto in ins if nombre == "FROM"]
    if not desde:
        return False, "no hay instruccion FROM"
    imagen = desde[0].split()[0]
    _, _, etiqueta = imagen.partition(":")
    if not etiqueta or etiqueta == "latest":
        return False, f"{imagen} no fija una version"
    return True, f"imagen base {imagen}"


def dependencias_antes(ins, _carpeta="."):
    pos = {"req": None, "pip": None, "codigo": None}
    for i, (nombre, resto) in enumerate(ins):
        if nombre == "COPY" and "requirements" in resto:
            clave = "req"
        elif nombre == "RUN" and "pip install" in resto:
            clave = "pip"
        elif nombre == "COPY":
            clave = "codigo"
        else:
            continue
        if pos[clave] is None:
            pos[clave] = i
    if pos["pip"] is None:
        return False, "no hay RUN pip install"
    if pos["codigo"] is not None and pos["codigo"] < pos["pip"]:
        return False, "se copia el codigo antes de instalar librerias"
    if pos["req"] is None or pos["req"] > pos["pip"]:
        return False, "requirements.txt no se copia antes de pip"
    return True, "requirements, pip install y despues el codigo"


def escucha_afuera(ins, _carpeta="."):
    for nombre, resto in ins:
        if nombre in ("CMD", "ENTRYPOINT") and "0.0.0.0" in resto:
            return True, "el comando escucha en 0.0.0.0"
    return False, "ningun CMD escucha en 0.0.0.0"


def usuario_comun(ins, _carpeta="."):
    usuarios = [resto.split()[0] for nombre, resto in ins if nombre == "USER"]
    if not usuarios:
        return False, "no hay USER: corre como root"
    if usuarios[-1] in ("root", "0"):
        return False, "el ultimo USER es root"
    return True, f"corre como {usuarios[-1]}"


def sin_secretos(ins, _carpeta="."):
    """Mira el NOMBRE de cada variable (no su valor): detecta una clave aunque el valor sea falso."""
    sospechosos = []
    for nombre, resto in ins:
        if nombre in ("ENV", "ARG"):
            nombres = re.findall(r"([A-Za-z_][A-Za-z0-9_]*)=", resto) or resto.split()[:1]
            sospechosos += [n for n in nombres if SECRETOS.search(n)]
    if sospechosos:
        return False, f"nombres sospechosos: {sospechosos}"
    return True, "ningun ENV ni ARG con nombre de secreto"


def ignora_lo_sensible(_ins, carpeta="."):
    texto = leer(os.path.join(carpeta, ".dockerignore"))
    if texto is None:
        return False, f"no existe .dockerignore en {carpeta}"
    lineas = {ln.strip() for ln in texto.splitlines()}
    faltan = [e for e in IGNORAR_MINIMO if e not in lineas]
    if faltan:
        return False, f"el .dockerignore no excluye {faltan}"
    return True, "excluye .env, .git y .venv"


def con_salud(ins, _carpeta="."):
    ok = any(nombre == "HEALTHCHECK" for nombre, _ in ins)
    return ok, "HEALTHCHECK declarado" if ok else "falta HEALTHCHECK"


COMPROBACIONES = [
    ("DF-1", "imagen base con version fija", base_fija),
    ("DF-2", "dependencias antes del codigo", dependencias_antes),
    ("DF-3", "el servicio escucha hacia afuera", escucha_afuera),
    ("DF-4", "usuario sin privilegios", usuario_comun),
    ("DF-5", "sin secretos en la imagen", sin_secretos),
    ("DF-6", ".dockerignore con lo sensible", ignora_lo_sensible),
    ("DF-7", "comprobacion de salud", con_salud),
]


def ejecutar(ruta):
    texto = leer(ruta)
    if texto is None:
        print(f"No se encontro {ruta}.")
        return False
    ins = instrucciones(texto)
    carpeta = os.path.dirname(ruta) or "."
    cumplidas = 0
    for id_, descripcion, prueba in COMPROBACIONES:
        ok, evidencia = prueba(ins, carpeta)
        estado = "PASA " if ok else "FALLA"
        print(f"{estado} {id_} {descripcion} -> {evidencia}")
        cumplidas += 1 if ok else 0
    print(f"\n{cumplidas} de {len(COMPROBACIONES)} reglas cumplidas")
    return cumplidas == len(COMPROBACIONES)


if __name__ == "__main__":
    ruta = sys.argv[1] if len(sys.argv) > 1 else "Dockerfile"
    sys.exit(0 if ejecutar(ruta) else 1)
