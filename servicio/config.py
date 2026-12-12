"""CONFIGURACION: lo que el servicio lee del entorno, sin revelar nunca un secreto (Bloque 38).

Idea de obra: es la "planilla de condiciones" del servicio. Los valores NO viven en el codigo
ni en la imagen de Docker: llegan al arrancar (variables de entorno o archivo .env).

Regla de oro: NADA se lee al importar este modulo. Si la clave se leyera en una linea suelta
al principio del archivo, el servicio ni siquiera arrancaria en un equipo sin clave, y nadie
podria abrir /docs. Por eso cada lectura vive dentro de una funcion y ocurre solo cuando alguien
la llama.

Secreto = quien lo tenga puede gastar tu dinero (GEMINI_API_KEY). Configuracion = no da poder
a nadie (ENTORNO, SERVICIO_SIMULADO): puede tener valor por omision y documentarse abiertamente.
"""
import os

from dotenv import load_dotenv

_cargado = False


class ConfiguracionIncompleta(Exception):
    """Falta una variable de entorno obligatoria."""


def cargar_entorno():
    """Lee el archivo .env (si existe) una sola vez; no pisa variables que ya vengan definidas.

    En Docker el .env no existe dentro de la imagen y las variables llegan desde compose.yaml,
    asi que esta llamada simplemente no encuentra nada y sigue.
    """
    global _cargado
    if not _cargado:
        load_dotenv()
        _cargado = True


def entorno():
    """Configuracion (no es secreto): 'desarrollo' por omision."""
    cargar_entorno()
    return os.environ.get("ENTORNO", "desarrollo")


def simulado():
    """Configuracion: con SERVICIO_SIMULADO=1 el modelo y los embeddings son simulados (sin clave, sin costo)."""
    cargar_entorno()
    return os.environ.get("SERVICIO_SIMULADO") == "1"


def modelo_configurado():
    """Informa SI hay clave, nunca CUAL es."""
    cargar_entorno()
    return bool(os.environ.get("GEMINI_API_KEY"))


def modelo_pedido():
    """Que modelo se quiere usar: "simulado" o "real" (Bloque 41).

    Si MODELO no esta definida se conserva la regla de siempre: SERVICIO_SIMULADO=1 pide el simulado
    y, sin esa variable, se pide el real. Un valor desconocido NO se ignora en silencio: es un error."""
    cargar_entorno()
    pedido = os.environ.get("MODELO", "").strip().lower()
    if pedido in ("simulado", "real"):
        return pedido
    if pedido:
        raise ConfiguracionIncompleta("MODELO debe valer 'simulado' o 'real'.")
    return "simulado" if simulado() else "real"


def respaldo_permitido():
    """El respaldo solo se activa si alguien lo permite a proposito: PERMITIR_RESPALDO=1."""
    cargar_entorno()
    return os.environ.get("PERMITIR_RESPALDO", "0") == "1"


def estado_modelo():
    """Texto para /salud: 'simulado', 'configurado' o 'sin clave'."""
    try:
        if modelo_pedido() == "simulado":
            return "simulado"
    except ConfiguracionIncompleta:
        return "configuracion invalida"
    return "configurado" if modelo_configurado() else "sin clave"


def clave_modelo():
    """Entrega la clave SOLO cuando alguien la pide. Sin valor por omision: un secreto que falta es un error."""
    cargar_entorno()
    clave = os.environ.get("GEMINI_API_KEY")
    if not clave:
        raise ConfiguracionIncompleta("Falta la variable de entorno GEMINI_API_KEY.")
    return clave
