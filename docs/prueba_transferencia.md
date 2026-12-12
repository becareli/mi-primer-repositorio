# Prueba de transferencia

Fecha: 2026-12-12
Lector: lectores IA, uno distinto por pasada (agentes sin contexto previo, Linux, Python 3.13, sin Docker): no son personas; los minutos son los del reloj del agente y no son comparables con los de una persona
Meta: llegar a la primera respuesta en 30 minutos o menos y sin preguntas.
Huella del registro: 0d74703c090b

## Pasadas

| Pasada | Minutos | Preguntas al autor | Resultado |
|---|---|---|---|
| 1 | 2 | 2 | no cumple |
| 2 | 2 | 1 | no cumple |
| 3 | 2 | 0 | cumple |

## Observaciones

| ID | Pasada | Momento | Qué pasó | Causa | Arreglo | Estado |
|---|---|---|---|---|---|---|
| O-01 | 1 | poner el servicio en marcha | docker ps dijo que no se podia conectar al servicio Docker; siguio por la via sin Docker del README | entorno | El README ahora dice que sin Docker solo se levanta la API: no hay panel de pruebas ni contenedores | resuelta |
| O-02 | 1 | instalar el entorno | el README pide Python 3.12 y la computadora tenia 3.13: dudo si servia, y funciono | documentacion | El README aclara que en Linux tambien funciono con la 3.13. Queda sin cambiar el bloque que junta comandos de Windows y de Linux: cada linea dice su sistema | resuelta |
| O-03 | 1 | leer la respuesta de /salud | api.md describia modelo como configurado o sin clave, pero el servicio devolvio simulado; modelo_activo no estaba en el README | documentacion | api.md y el README describen igual los dos campos y sus valores | resuelta |
| O-05 | 1 | hacer preguntas propias | una pregunta fuera de tema (la capital de Francia) recibio un borrador con una cita de la LGUC en vez de derivarse; el README lo explica en Limitaciones conocidas, api.md no | documentacion | api.md avisa junto a POST /consultas que con el modelo simulado una pregunta fuera de tema recibe igual un borrador (LIM-01) | resuelta |
| O-06 | 1 | hacer preguntas propias | una vivienda de 3000 m2 salio como edificio de uso publico y con informe obligatorio; los documentos no dicen si el destino cuenta ni cuando informe_obligatorio difiere de uso_publico | producto | Declarada como LIM-05 (el uso publico se decide solo por la carga); api.md dice que se decide sin mirar el destino y que informe_obligatorio hoy es siempre igual a uso_publico | declarada |
| O-07 | 2 | poner el servicio en marcha | probo docker ps antes de arrancar y dijo que no se podia conectar; siguio sin Docker | entorno | El README dice en Como arrancar que ese mensaje significa que Docker no esta en marcha y que se puede seguir sin Docker | resuelta |
| O-08 | 2 | arrancar sin Docker | copio .env.example a .env y arranco uvicorn sin exportar variables; no supo si el servicio lee .env solo | documentacion | El README dice que el servicio lee el .env solo y que no hace falta exportar variables | resuelta |
| O-09 | 2 | leer el README | la seccion 1 pide escribir una clave real y usa comandos de Windows, y contradice el camino rapido que dice dejar la clave vacia | documentacion | La seccion 1 avisa que es el detalle del Bloque 1, con modelo real y comandos de Windows, y manda a Como arrancar | resuelta |
| O-10 | 2 | usar los ejemplos en Python | los ejemplos de api.md usan el paquete httpx2, nombre inusual; funciono porque ya estaba instalado | documentacion | api.md dice que httpx2 se instala con pip install -r requirements.txt | resuelta |
| O-11 | 2 | decidir sobre el borrador | repetir la aprobacion dio 404 sin distinguir folio ya resuelto de folio que nunca existio | expectativa | api.md aclara que un folio ya resuelto responde 404, igual que uno que no existe | resuelta |
| O-12 | 2 | hacer preguntas propias | dos consultas de texto dieron borrador fijo con fuentes distintas; sin una lista de preguntas con su norma esperada no pudo decir si lo citado era correcto | expectativa | El README dice que en modo simulado solo se comprueba borrador_pendiente, un folio y una fuente, y que la fuente puede cambiar sin ser la correcta (LIM-01) | resuelta |
| O-13 | 3 | poner el servicio en marcha | el README hablaba de Docker Desktop, que no existe en Linux; ahi el motivo es que el servicio de Docker no esta en marcha | entorno | El README distingue Windows y macOS (abrir Docker Desktop) de Linux (iniciar el servicio de Docker) | resuelta |
| O-14 | 3 | leer el README | el README es largo y sus secciones 1 a 4 usan comandos de Windows y el modelo real; siguio la nota de la seccion 1 y el aviso del camino rapido, y todo funciono | documentacion | La nota de la seccion 1 (agregada tras la pasada 2) funciono: el lector la siguio sin dudas. El largo del README queda como esta | resuelta |
| O-15 | 3 | provocar un error | GET en /consultas dio 405 con el mensaje Method Not Allowed en ingles; el README lo mencionaba pero api.md no | documentacion | api.md explica en Formato de los errores el 404 y el 405 que lanza el framework, y que su mensaje viene en ingles | resuelta |
| O-16 | 3 | hacer preguntas propias | no pudo juzgar si la respuesta de dos consultas de texto era correcta, porque el modelo simulado devuelve un texto fijo; el documento ya lo advertia | expectativa | Nada nuevo: la aclaracion del README (solo se comprueba borrador_pendiente, un folio y una fuente) fue suficiente para no preguntar | resuelta |
