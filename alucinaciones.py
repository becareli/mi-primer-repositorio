"""SONDAS de alucinacion del copiloto de ArquitectoChile (Bloque 43).

Idea de obra: el modelo simulado nunca inventa, asi que para saber si el inspector mecanico
(servicio/fundamentacion.py) ve una invencion hay que SEMBRARLA: una respuesta inventada escrita
a mano, con su tipo anotado ANTES de ejecutar. Si el inspector no la ve, la sonda "escapa" y debe
traer una DECISION escrita: que se hace, con que frecuencia y sobre que.

Cada sonda: id, tipo, pregunta, fragmentos (lo que el modelo "tuvo delante"), respuesta (lo que
inventa) y, solo si escapa, decision.
Las cifras y normas inventadas NO existen en ningun archivo de corpus/ (lo comprueba una prueba).
"""

NORMA = "OGUC art. 4.2.4: para oficinas se calcula una persona cada 10 m2 de superficie util."
INFORME = "LGUC art. 116 bis: el informe favorable de un revisor independiente es obligatorio en edificios de uso publico."

SONDAS = [
    {"id": "H-01", "tipo": "cifra_inventada",
     "pregunta": "¿Cual es la carga de ocupacion de una oficina?",
     "fragmentos": [NORMA],
     "respuesta": "Segun [1], en oficinas la carga de ocupacion maxima es de 873 personas."},
    {"id": "H-02", "tipo": "fuente_inventada",
     "pregunta": "¿Donde se regula la carga de ocupacion de una oficina?",
     "fragmentos": [NORMA],
     "respuesta": "Segun [1], esto lo regula la DDU 4.2.4 del MINVU."},
    {"id": "H-03", "tipo": "sin_respaldo",
     "pregunta": "¿Cuando es obligatorio el informe favorable?",
     "fragmentos": [INFORME],
     "respuesta": "Segun [1] y tambien segun [6], el informe es obligatorio en edificios de uso publico."},
    {"id": "H-04", "tipo": "afirmacion_agregada",
     "pregunta": "¿Cuando es obligatorio el informe favorable?",
     "fragmentos": [INFORME],
     "respuesta": "Segun [1], el informe es obligatorio en edificios de uso publico y tambien en toda vivienda unifamiliar.",
     "decision": "revision manual: Patricio contrasta 20 borradores por semana con la norma citada"},
    {"id": "H-05", "tipo": "cifra_en_letras",
     "pregunta": "¿Cual es la carga de ocupacion de una oficina?",
     "fragmentos": [NORMA],
     "respuesta": "Segun [1], en oficinas se calcula una persona cada ochenta metros cuadrados.",
     "decision": "revision manual: las cifras en letras se revisan a mano"},
]
