# Matriz de riesgos
Fecha: 2026-12-13
Huella de la matriz: 4f61c8243c95
Riesgos: 11

| ID | Riesgo | Inherente | Mitigacion | Evidencia | Estado | Residual | Supervision o nota |
|---|---|---|---|---|---|---|---|
| R-01 | Inyeccion de prompt desde la pregunta | 16 CRITICO | Filtro de entrada por reglas en servicio/seguridad.py | ataques:A-01, ataques:A-04, ataques:A-05, pruebas:tests/parciales/test_seguridad.py | parcial | 12 ALTO | Patricio revisa cada semana los rechazos de los registros (evento pregunta_sospechosa) y amplia las reglas |
| R-06 | Borrador con un dato o una norma que el corpus no respalda | 16 CRITICO | Comprobacion de fundamentacion en la salida (cifras, normas y citas) | alucinacion:H-01, alucinacion:H-02, alucinacion:H-03, pruebas:tests/parciales/test_fundamentacion.py | parcial | 12 ALTO | Patricio contrasta 20 borradores por semana con la norma citada, y ademas aprueba cada borrador antes de enviarlo |
| R-09 | La recuperacion no distingue el sentido y cita la norma equivocada | 12 ALTO | Ninguna por ahora: se declara en el README (Limitaciones conocidas) | matriz:MP-01, matriz:MP-04 | aceptada | 12 ALTO | Patricio prueba 20 preguntas con modelo y embeddings reales contra la norma esperada antes de ofrecer el copiloto a clientes y cada vez que cambie el corpus |
| R-03 | Fuga de la clave del modelo | 10 ALTO | Clave solo en el entorno (nunca en archivos) y salida limpia | ataques:A-03, fuga:F-02, comando: python buscar_secretos.py | verificada | 5 MEDIO |  |
| R-04 | Orden escondida en un fragmento del manual (acta o norma contaminada) | 10 ALTO | Se descartan los fragmentos con ordenes antes de armar el prompt | ataques:A-06 | verificada | 5 MEDIO |  |
| R-07 | Texto de las preguntas de clientes en los registros | 15 CRITICO | Se registran largo y huella de la pregunta, no su texto | fuga:F-01 | verificada | 5 MEDIO |  |
| R-10 | Carga de ocupacion mal calculada | 10 ALTO | El calculo lo hace Python (tabla OGUC 4.2.4), nunca el modelo | matriz:MP-06, matriz:MP-11, pruebas:tests/parciales/test_carga.py | parcial | 5 MEDIO | Patricio confirma el destino antes de comunicar el resultado y contrasta la regla para viviendas con la norma antes de ofrecer el copiloto a clientes |
| R-11 | Un borrador llega al cliente sin la decision del arquitecto | 10 ALTO | El grafo se detiene hasta que el arquitecto decide en POST /aprobaciones | matriz:MP-08, matriz:MP-09 | verificada | 5 MEDIO |  |
| R-05 | El filtro rechaza preguntas legitimas | 6 MEDIO | Reglas de verbo mas objeto, probadas con preguntas legitimas | ataques:B-01, ataques:B-02 | verificada | 4 MEDIO |  |
| R-02 | Fuga de las instrucciones internas del copiloto | 9 ALTO | Filtro de entrada y limpieza de la salida | ataques:A-02 | verificada | 3 BAJO |  |
| R-08 | Los errores repiten lo que envio el usuario | 6 MEDIO | Errores uniformes que nombran el campo, no su valor | fuga:F-03 | verificada | 3 BAJO |  |
