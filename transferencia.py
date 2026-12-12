"""Registro de la prueba de transferencia con otra persona.

Una persona que no conoce el proyecto lo pone en marcha usando solo el README y docs/api.md, mientras
quien lo hizo la observa sin ayudarla. Aqui se anota lo que paso, no lo que se quiso decir.

ESTE ARCHIVO ESTA VACIO A PROPOSITO: los datos son los de una prueba real. Se llenan despues de la sesion,
siguiendo docs/guia_prueba_transferencia.md. Mientras no haya una pasada, `python verificar_transferencia.py`
falla, y es lo correcto: nadie ha probado todavia que otra persona pueda usar el proyecto.

Formato de una pasada:
    {"numero": 1, "minutos": 34, "preguntas_al_autor": 2, "llego_a_respuesta": True}

Formato de una observacion (una por cada momento en que la persona se detuvo):
    {"id": "T-01", "pasada": 1, "momento": "usar la API",
     "que_paso": "lo que ocurrio, con las palabras de la persona",
     "pregunto": False,                      # True si tuvo que preguntarle al autor
     "causa": "documentacion",               # una de CAUSAS
     "arreglo": "que se hizo para que no vuelva a pasar",
     "verificacion": ("docs/api.md", "frase que debe aparecer cuando el arreglo esta hecho"),
     "estado": "resuelta"}                   # una de ESTADOS
  Si la causa es "producto" no hay "verificacion": lleva "ref": "LIM-05" (la limitacion que lo declara)
  y "estado": "declarada".
"""

LECTOR = "pendiente: nombre de la persona que prueba y su sistema operativo"
META = {"minutos": 30, "preguntas": 0}

CAUSAS = ("documentacion", "entorno", "expectativa", "producto")
ESTADOS = ("resuelta", "declarada")

PASADAS = []

OBSERVACIONES = []
