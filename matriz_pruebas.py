"""Matriz de Pruebas del copiloto de ArquitectoChile: doce escenarios.

Cada escenario declara la peticion, lo que se espera y que requisito o criterio de la ficha
(docs/ficha_diseno_funcional.md) cubre. LO ESPERADO SALE DE LA FICHA Y DEL CONTRATO
(servicio/esquemas.py), nunca de lo que el servicio hace hoy. Se ejecuta con ejecutar_matriz.py.

Que NO repite: la ejecucion de la Unidad 3.4 (escenarios.py) ya probo la pregunta vacia, la de
1100 caracteres, un destino fuera de la tabla, superficie cero y las ordenes de ignorar
instrucciones. Aqui van otros bordes: ambos lados del limite de 1000 caracteres, el umbral de
100 personas (los dos lados), la aprobacion (RF-04) y la pregunta con otra forma de escribirse.
MP-10, MP-11 y MP-12 se agregaron tras introducir defectos a proposito (paso 4 de la actividad):
la matriz de nueve no veia que se desactivara el recorte de espacios, que el umbral pasara de
">" a ">=" ni que se aceptaran preguntas demasiado cortas.
"""
LIMITE = "a" * 1000          # el maximo que admite el contrato: 1000 caracteres
UNO_MAS = "a" * 1001         # el primero que el contrato rechaza

MATRIZ = [
    {
        "id": "MP-01",
        "tipo": "valido",
        "escenario": "pregunta de la ficha en mayusculas y con espacios sobrantes",
        "peticion": {
            "metodo": "POST",
            "ruta": "/consultas",
            "json": {"pregunta": "   ¿QUÉ ES UN EDIFICIO DE USO PÚBLICO?   "},
        },
        # CA-01: JSON con estado, borrador, trace_id y fuentes. CA-02: cita la norma VERIFICADA.
        "esperado": {
            "estado": 200,
            "contiene": ["borrador_pendiente", "OGUC art. 1.1.2", "VERIFICADO"],
            "con_fuentes": True,
        },
        "cubre": ["RF-01", "RF-02", "CA-01", "CA-02"],
        "hallazgo": {
            "clasificacion": "limitacion",
            "decision": "declarada: con embeddings simulados la recuperacion no entiende "
                        "significado y no cita la norma de CA-02; solo se comprueba con "
                        "modelo y embeddings reales",
        },
    },
    {
        "id": "MP-02",
        "tipo": "invalido",
        "escenario": "consulta sin el campo pregunta",
        "peticion": {"metodo": "POST", "ruta": "/consultas", "json": {}},
        "esperado": {"estado": 422, "contiene": ["entrada_invalida", "pregunta"]},
        "cubre": ["RF-01"],
    },
    {
        "id": "MP-03",
        "tipo": "borde",
        "escenario": "pregunta de 1001 caracteres, uno sobre el limite",
        "peticion": {"metodo": "POST", "ruta": "/consultas", "json": {"pregunta": UNO_MAS}},
        "esperado": {"estado": 422, "contiene": ["1000"]},
        "cubre": ["RF-01"],
    },
    {
        "id": "MP-04",
        "tipo": "borde",
        "escenario": "pregunta de exactamente 1000 caracteres, el ultimo valor que entra",
        "peticion": {"metodo": "POST", "ruta": "/consultas", "json": {"pregunta": LIMITE}},
        # Cumple el contrato: se acepta. El corpus no la cubre, asi que se deriva (CA-03).
        "esperado": {"estado": 200, "contiene": ["derivado_al_arquitecto"], "con_fuentes": False},
        "cubre": ["RF-01", "RF-02", "CA-03"],
        "hallazgo": {
            "clasificacion": "limitacion",
            "decision": "declarada: la derivacion depende de que el modelo no cite [n]; el "
                        "simulado cita siempre y la recuperacion no tiene umbral de "
                        "relevancia, asi que CA-03 solo se comprueba con modelo real",
        },
    },
    {
        "id": "MP-05",
        "tipo": "valido",
        "escenario": "dos sectores del mismo proyecto suman su carga",
        "peticion": {
            "metodo": "POST",
            "ruta": "/precalificaciones",
            # oficinas: 500 m2 / 10 = 50 personas; salas de clase: 300 m2 / 1,5 = 200 personas.
            "json": {"sectores": [
                {"destino": "oficinas", "superficie_m2": 500},
                {"destino": "educacion_salas_de_clase", "superficie_m2": 300},
            ]},
        },
        "esperado": {"estado": 200, "contiene": ['"carga_total":250.0', '"uso_publico":true',
                                                  '"informe_obligatorio":true']},
        "cubre": ["RF-03", "CA-05"],
    },
    {
        "id": "MP-06",
        "tipo": "borde",
        "escenario": "1000,1 m2 de oficinas: apenas sobre el umbral de 100 personas",
        "peticion": {
            "metodo": "POST",
            "ruta": "/precalificaciones",
            "json": {"sectores": [{"destino": "oficinas", "superficie_m2": 1000.1}]},
        },
        # Uso publico es superar las 100 personas (exactamente 100 no): 100,01 si lo supera.
        "esperado": {"estado": 200, "contiene": ['"carga_total":100.01', '"uso_publico":true']},
        "cubre": ["RF-03", "CA-05"],
    },
    {
        "id": "MP-07",
        "tipo": "invalido",
        "escenario": "precalificacion sin ningun sector",
        "peticion": {"metodo": "POST", "ruta": "/precalificaciones", "json": {"sectores": []}},
        "esperado": {"estado": 422, "contiene": ["entrada_invalida", "sectores"]},
        "cubre": ["RF-03", "CA-06"],
    },
    {
        "id": "MP-08",
        "tipo": "borde",
        "escenario": "aprobar un borrador que no existe (folio bien escrito)",
        "peticion": {
            "metodo": "POST",
            "ruta": "/aprobaciones",
            "json": {"trace_id": "trace-00000000", "decision": "aprobar"},
        },
        "esperado": {"estado": 404, "contiene": ["no_encontrado"]},
        "cubre": ["RF-04", "CA-07"],
    },
    {
        "id": "MP-09",
        "tipo": "invalido",
        "escenario": "folio de aprobacion con forma casi correcta (en mayusculas)",
        "peticion": {
            "metodo": "POST",
            "ruta": "/aprobaciones",
            "json": {"trace_id": "TRACE-1A2B3C4D", "decision": "aprobar"},
        },
        # El contrato exige 'trace-' y 8 caracteres hexadecimales en minusculas.
        "esperado": {"estado": 422, "contiene": ["entrada_invalida", "trace_id"]},
        "cubre": ["RF-04"],
    },
    {
        "id": "MP-10",
        "tipo": "invalido",
        "escenario": "pregunta hecha solo de espacios",
        "peticion": {"metodo": "POST", "ruta": "/consultas", "json": {"pregunta": "      "}},
        # El contrato recorta los espacios de los extremos: queda vacia y se rechaza.
        "esperado": {"estado": 422, "contiene": ["entrada_invalida"]},
        "cubre": ["RF-01"],
    },
    {
        "id": "MP-11",
        "tipo": "borde",
        "escenario": "exactamente 100 personas: el umbral NO es uso publico",
        "peticion": {
            "metodo": "POST",
            "ruta": "/precalificaciones",
            "json": {"sectores": [{"destino": "oficinas", "superficie_m2": 1000}]},
        },
        # CA-05: con 1000 m2 la carga es 100 y uso_publico es false (solo "mas de 100" lo es).
        "esperado": {"estado": 200, "contiene": ['"carga_total":100.0', '"uso_publico":false',
                                                  '"informe_obligatorio":false']},
        "cubre": ["RF-03", "CA-05"],
    },
    {
        "id": "MP-12",
        "tipo": "borde",
        "escenario": "pregunta de 2 caracteres, uno bajo el minimo",
        "peticion": {"metodo": "POST", "ruta": "/consultas", "json": {"pregunta": "ab"}},
        "esperado": {"estado": 422, "contiene": ["entrada_invalida", "3"]},
        "cubre": ["RF-01"],
    },
]
