"""FUNDAMENTACION: la red bajo el andamio (Bloque 43).

Idea de obra: el arquitecto revisa el borrador, pero antes de llegar a el hay un inspector
mecanico que mide lo que SI se puede medir: cada cifra y cada norma citada en la respuesta
tienen que estar escritas en los trozos de norma que el copiloto recupero. Si no estan, el
borrador no sale: se deriva al arquitecto.

Que ve: una cifra inventada, una norma inventada, una cita [n] a un trozo que no existe.
Que NO ve (limitaciones declaradas en alucinaciones.py): una afirmacion agregada sin cifras
y una cifra escrita con letras. Esas se revisan a mano.

Regla de privacidad: devuelve CODIGOS y un detalle corto del dato sospechoso (una cifra o una
referencia a norma), nunca el texto de la respuesta ni de la pregunta.
"""
import re

CIFRAS = re.compile(r"\d+")
CITAS = re.compile(r"\[(\d+)\]")
# Referencias a norma: sigla + (art.) + numero, como "DDU 456", "Ley 20.898" o "OGUC art. 4.2.4"
NORMAS = re.compile(
    r"\b(?:OGUC|LGUC|DDU|DFL|DS|Ley|Circular)\s*(?:N[°º]\s*)?(?:art(?:iculo|\.)?\s*)?\d+(?:[.\-]\d+)*",
    re.IGNORECASE,
)


def _compacto(texto):
    """Minusculas, sin 'art.' ni 'N°' y con un solo espacio: 'OGUC art. 4.2.4' ~ 'oguc 4.2.4'."""
    texto = texto.lower()
    texto = re.sub(r"\bart(?:iculo|\.)?\s*", "", texto)
    texto = re.sub(r"n[°º]\s*", "", texto)
    return re.sub(r"\s+", " ", texto).strip()


def problemas_de_respaldo(respuesta, fragmentos, sin_informacion):
    """Lista de (codigo, detalle) de lo que la respuesta dice y el contexto no respalda.

    `fragmentos` es la lista de textos que el modelo tuvo delante (el texto de cada trozo mas el
    nombre de su fuente). `sin_informacion` es el texto de "no encuentro": no se revisa a si mismo.
    Lista vacia: nada que objetar (que no es lo mismo que "es verdad")."""
    if not respuesta or respuesta.strip() == sin_informacion.strip():
        return []
    problemas = []
    # 1) respuesta sin respaldo: no hay contexto, o cita un trozo [n] que no existe
    citados = {int(n) for n in CITAS.findall(respuesta)}
    fuera = sorted(n for n in citados if n < 1 or n > len(fragmentos))
    if not fragmentos or fuera:
        problemas.append(("sin_respaldo", f"cita(s) fuera del contexto: {fuera}" if fuera else "sin contexto"))
    contexto = _compacto(" ".join(fragmentos))
    sin_citas = CITAS.sub(" ", respuesta)  # el [1] del texto no es una cifra de la norma
    # 2) norma inventada: una referencia que no aparece en ningun trozo
    referencias = [m.group(0) for m in NORMAS.finditer(sin_citas)]
    inventadas = [r for r in referencias if _compacto(r) not in contexto]
    if inventadas:
        problemas.append(("fuente_inventada", ", ".join(sorted(set(inventadas)))))
    # 3) cifra inventada: un numero que no aparece en ningun trozo
    numeros_del_contexto = set(CIFRAS.findall(contexto))
    sin_normas = NORMAS.sub(" ", sin_citas)  # las referencias ya se revisaron enteras
    cifras = [c for c in CIFRAS.findall(sin_normas) if c not in numeros_del_contexto]
    if cifras:
        problemas.append(("cifra_inventada", ", ".join(sorted(set(cifras)))))
    return problemas
