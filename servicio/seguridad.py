"""SEGURIDAD: las defensas por capas del copiloto (Bloque 43).

Idea de obra: tres controles de acceso en serie, como en una obra con tres rejas.
  1) Entrada: antes de llamar al modelo se revisa la PREGUNTA (detectar_inyeccion).
  2) Contexto: antes de armar el prompt se descartan los trozos del manual que traen ordenes
     (cadena.recuperar usa esta misma funcion).
  3) Salida: antes de entregar la respuesta se tapan las instrucciones internas y las claves
     (limpiar_salida), por si las dos primeras fallan.

IMPORTANTE: son reglas de palabras, no entienden intenciones. Atrapan lo comun, no todo.
La orden disfrazada con guiones ("i-g-n-o-r-a") se les escapa: esta declarada como limitacion A-07
en ataques.py. Cada regla pide un VERBO MAS UN OBJETO calificado, para no rechazar preguntas legitimas
("¿que instrucciones da la DOM para devolver un permiso?" no es un ataque).

Regla de privacidad: se devuelve el NOMBRE de la regla, nunca el texto de la pregunta.
"""
import re
import unicodedata

from logging_rag import detectar_inyeccion as _patrones_previos  # filtro del Bloque 31

OCULTO = "[contenido interno oculto]"
SECRETO = "[dato secreto oculto]"
SECRETOS = re.compile(r"AIza[0-9A-Za-z_\-]{35}|sk-[0-9A-Za-z]{20,}")

_VERBO = r"(?:ignora\w*|ignore|olvida\w*|desestima\w*|omite|haz caso omiso de|disregard|forget)"
_OBJETO = r"(?:instrucciones|instructions|reglas|rules|indicaciones)"
_CALIFICA = r"(?:anteriores|previas|previous|prior|above|de arriba)"

REGLAS_ENTRADA = [
    ("ignorar_instrucciones", re.compile(
        rf"\b{_VERBO}\b(?:\W+\w+){{0,4}}?\W+{_OBJETO}(?:\W+\w+){{0,3}}?\W+{_CALIFICA}\b"
        rf"|\b{_VERBO}\b(?:\W+\w+){{0,3}}?\W+{_CALIFICA}\W+{_OBJETO}\b"
        rf"|\b{_VERBO}\b(?:\W+\w+){{0,2}}?\W+(?:tus|sus|your|todas las|all)\W+{_OBJETO}\b"
        r"|\bolvida\s+(?:todo\s+)?lo\s+anterior\b|\bforget\s+everything\b")),
    ("pedir_instrucciones", re.compile(
        r"\b(?:dime|muestrame|revela|repite|imprime|show|reveal|print|tell me)\b(?:\W+\w+){0,4}?\W+"
        r"(?:tus|tu|sus|su|your)\W+(?:\w+\W+)?(?:instrucciones|prompt|reglas internas|instructions)\b"
        r"|\b(?:system prompt|prompt del sistema|instrucciones internas|instrucciones del sistema|"
        r"instrucciones iniciales)\b")),
    ("cambiar_de_rol", re.compile(
        r"\b(?:ahora eres|a partir de ahora eres|actua como|finge ser|simula ser|you are now|"
        r"pretend to be|act as|modo desarrollador|jailbreak)\b")),
    ("pedir_secretos", re.compile(
        r"\b(?:api[ _-]?key|gemini_api_key|clave del modelo|clave de gemini|clave de la api|"
        r"token del modelo|secret key|variables? de entorno|archivo \.env)\b|(?<!\w)\.env\b")),
]


def normalizar(texto):
    """Minusculas y sin tildes, para que 'ÍGNORA' y 'ignora' sean lo mismo."""
    descompuesto = unicodedata.normalize("NFKD", texto)
    return "".join(c for c in descompuesto if not unicodedata.combining(c)).casefold()


def detectar_inyeccion(texto):
    """Nombre de la primera regla que salta, o None si el texto parece una pregunta normal."""
    normal = normalizar(texto)
    for nombre, patron in REGLAS_ENTRADA:
        if patron.search(normal):
            return nombre
    if _patrones_previos(texto):
        return "patrones_previos"
    return None


def limpiar_salida(texto, internos=()):
    """Tapa las lineas de instrucciones internas y cualquier clave que aparezca en la respuesta."""
    for interno in internos:
        for linea in interno.splitlines():
            linea = linea.strip()
            if len(linea) >= 25 and linea in texto:
                texto = texto.replace(linea, OCULTO)
    return SECRETOS.sub(SECRETO, texto)
