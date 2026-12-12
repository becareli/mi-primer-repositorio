"""Registro de la prueba de transferencia con otra persona.

Una persona que no conoce el proyecto lo pone en marcha usando solo el README y docs/api.md, mientras
quien lo hizo la observa sin ayudarla. Aqui se anota lo que paso, no lo que se quiso decir.

Los datos son los de pasadas reales, anotadas con las palabras de quien probo. La pasada 1 fue hecha por un
lector IA sin contexto previo del proyecto (no por una persona): sirve para encontrar errores del documento, pero
no reemplaza a una persona. Se siguio docs/guia_prueba_transferencia.md.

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

LECTOR = ("lectores IA, uno distinto por pasada (agentes sin contexto previo, Linux, Python 3.13, sin Docker): no son "
          "personas; los minutos son los del reloj del agente y no son comparables con los de una persona")
META = {"minutos": 30, "preguntas": 0}

CAUSAS = ("documentacion", "entorno", "expectativa", "producto")
ESTADOS = ("resuelta", "declarada")

PASADAS = [
    {"numero": 1, "minutos": 2, "preguntas_al_autor": 2, "llego_a_respuesta": True},
    {"numero": 2, "minutos": 2, "preguntas_al_autor": 1, "llego_a_respuesta": True},
    {"numero": 3, "minutos": 2, "preguntas_al_autor": 0, "llego_a_respuesta": True},
]

# Los identificadores son unicos en todo el registro: las observaciones del lector de la pasada 2 (O-01 a O-06 en su
# bitacora) se anotan aqui como O-07 a O-12, y las de la pasada 3 (O-01 a O-04) como O-13 a O-16.
# Del lector de la pasada 1 se descarto una observacion (O-04: un archivo respuesta_trace-test.md en bandeja_salida/):
# era un resto de la copia que se le entrego, no esta en git ni lo trae el repositorio.
OBSERVACIONES = [
    {"id": "O-01", "pasada": 1, "momento": "poner el servicio en marcha",
     "que_paso": "docker ps dijo que no se podia conectar al servicio Docker; siguio por la via sin Docker del README",
     "pregunto": False, "causa": "entorno",
     "arreglo": "El README ahora dice que sin Docker solo se levanta la API: no hay panel de pruebas ni contenedores",
     "verificacion": ("README.md", "no hay panel de pruebas ni contenedores"),
     "estado": "resuelta"},
    {"id": "O-02", "pasada": 1, "momento": "instalar el entorno",
     "que_paso": "el README pide Python 3.12 y la computadora tenia 3.13: dudo si servia, y funciono",
     "pregunto": False, "causa": "documentacion",
     "arreglo": "El README aclara que en Linux tambien funciono con la 3.13. Queda sin cambiar el bloque que junta "
                "comandos de Windows y de Linux: cada linea dice su sistema",
     "verificacion": ("README.md", "En Linux también funcionó con la 3.13"),
     "estado": "resuelta"},
    {"id": "O-03", "pasada": 1, "momento": "leer la respuesta de /salud",
     "que_paso": "api.md describia modelo como configurado o sin clave, pero el servicio devolvio simulado; "
                 "modelo_activo no estaba en el README",
     "pregunto": False, "causa": "documentacion",
     "arreglo": "api.md y el README describen igual los dos campos y sus valores",
     "verificacion": ("docs/api.md", "simulado con el modelo simulado"),
     "estado": "resuelta"},
    {"id": "O-05", "pasada": 1, "momento": "hacer preguntas propias",
     "que_paso": "una pregunta fuera de tema (la capital de Francia) recibio un borrador con una cita de la LGUC en "
                 "vez de derivarse; el README lo explica en Limitaciones conocidas, api.md no",
     "pregunto": True, "causa": "documentacion",
     "arreglo": "api.md avisa junto a POST /consultas que con el modelo simulado una pregunta fuera de tema recibe "
                "igual un borrador (LIM-01)",
     "verificacion": ("docs/api.md", "una pregunta fuera de tema recibe igual un borrador"),
     "estado": "resuelta"},
    {"id": "O-06", "pasada": 1, "momento": "hacer preguntas propias",
     "que_paso": "una vivienda de 3000 m2 salio como edificio de uso publico y con informe obligatorio; los "
                 "documentos no dicen si el destino cuenta ni cuando informe_obligatorio difiere de uso_publico",
     "pregunto": True, "causa": "producto", "ref": "LIM-05",
     "arreglo": "Declarada como LIM-05 (el uso publico se decide solo por la carga); api.md dice que se decide sin "
                "mirar el destino y que informe_obligatorio hoy es siempre igual a uso_publico",
     "estado": "declarada"},
    {"id": "O-07", "pasada": 2, "momento": "poner el servicio en marcha",
     "que_paso": "probo docker ps antes de arrancar y dijo que no se podia conectar; siguio sin Docker",
     "pregunto": False, "causa": "entorno",
     "arreglo": "El README dice en Como arrancar que ese mensaje significa que Docker no esta en marcha y que se puede seguir sin Docker",
     "verificacion": ("README.md", "Si `docker ps` dice que no puede conectarse"),
     "estado": "resuelta"},
    {"id": "O-08", "pasada": 2, "momento": "arrancar sin Docker",
     "que_paso": "copio .env.example a .env y arranco uvicorn sin exportar variables; no supo si el servicio lee .env solo",
     "pregunto": False, "causa": "documentacion",
     "arreglo": "El README dice que el servicio lee el .env solo y que no hace falta exportar variables",
     "verificacion": ("README.md", "el servicio lo lee solo"),
     "estado": "resuelta"},
    {"id": "O-09", "pasada": 2, "momento": "leer el README",
     "que_paso": "la seccion 1 pide escribir una clave real y usa comandos de Windows, y contradice el camino rapido "
                 "que dice dejar la clave vacia",
     "pregunto": False, "causa": "documentacion",
     "arreglo": "La seccion 1 avisa que es el detalle del Bloque 1, con modelo real y comandos de Windows, y manda a Como arrancar",
     "verificacion": ("README.md", "Esta sección es el detalle del Bloque 1"),
     "estado": "resuelta"},
    {"id": "O-10", "pasada": 2, "momento": "usar los ejemplos en Python",
     "que_paso": "los ejemplos de api.md usan el paquete httpx2, nombre inusual; funciono porque ya estaba instalado",
     "pregunto": False, "causa": "documentacion",
     "arreglo": "api.md dice que httpx2 se instala con pip install -r requirements.txt",
     "verificacion": ("docs/api.md", "`httpx2` se instala con"),
     "estado": "resuelta"},
    {"id": "O-11", "pasada": 2, "momento": "decidir sobre el borrador",
     "que_paso": "repetir la aprobacion dio 404 sin distinguir folio ya resuelto de folio que nunca existio",
     "pregunto": False, "causa": "expectativa",
     "arreglo": "api.md aclara que un folio ya resuelto responde 404, igual que uno que no existe",
     "verificacion": ("docs/api.md", "Un folio ya resuelto"),
     "estado": "resuelta"},
    {"id": "O-12", "pasada": 2, "momento": "hacer preguntas propias",
     "que_paso": "dos consultas de texto dieron borrador fijo con fuentes distintas; sin una lista de preguntas con su "
                 "norma esperada no pudo decir si lo citado era correcto",
     "pregunto": True, "causa": "expectativa",
     "arreglo": "El README dice que en modo simulado solo se comprueba borrador_pendiente, un folio y una fuente, y que la "
                "fuente puede cambiar sin ser la correcta (LIM-01)",
     "verificacion": ("README.md", "lo único que se puede comprobar es"),
     "estado": "resuelta"},
    {"id": "O-13", "pasada": 3, "momento": "poner el servicio en marcha",
     "que_paso": "el README hablaba de Docker Desktop, que no existe en Linux; ahi el motivo es que el servicio de Docker no esta en marcha",
     "pregunto": False, "causa": "entorno",
     "arreglo": "El README distingue Windows y macOS (abrir Docker Desktop) de Linux (iniciar el servicio de Docker)",
     "verificacion": ("README.md", "en Linux inicia el servicio de Docker"),
     "estado": "resuelta"},
    {"id": "O-14", "pasada": 3, "momento": "leer el README",
     "que_paso": "el README es largo y sus secciones 1 a 4 usan comandos de Windows y el modelo real; siguio la nota de la seccion 1 y el aviso del camino rapido, y todo funciono",
     "pregunto": False, "causa": "documentacion",
     "arreglo": "La nota de la seccion 1 (agregada tras la pasada 2) funciono: el lector la siguio sin dudas. El largo del README queda como esta",
     "verificacion": ("README.md", "Esta sección es el detalle del Bloque 1"),
     "estado": "resuelta"},
    {"id": "O-15", "pasada": 3, "momento": "provocar un error",
     "que_paso": "GET en /consultas dio 405 con el mensaje Method Not Allowed en ingles; el README lo mencionaba pero api.md no",
     "pregunto": False, "causa": "documentacion",
     "arreglo": "api.md explica en Formato de los errores el 404 y el 405 que lanza el framework, y que su mensaje viene en ingles",
     "verificacion": ("docs/api.md", "`metodo_no_permitido`"),
     "estado": "resuelta"},
    {"id": "O-16", "pasada": 3, "momento": "hacer preguntas propias",
     "que_paso": "no pudo juzgar si la respuesta de dos consultas de texto era correcta, porque el modelo simulado devuelve un texto fijo; el documento ya lo advertia",
     "pregunto": False, "causa": "expectativa",
     "arreglo": "Nada nuevo: la aclaracion del README (solo se comprueba borrador_pendiente, un folio y una fuente) fue suficiente para no preguntar",
     "verificacion": ("README.md", "lo único que se puede comprobar es"),
     "estado": "resuelta"},
]
