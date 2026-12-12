# Guía de la prueba de transferencia

Sirve para comprobar que otra persona puede poner en marcha el copiloto usando solo `README.md` y `docs/api.md`.
Quien escribió un documento no puede leerlo como si fuera nuevo: la única forma de saberlo es mirar a otra persona
intentarlo. Los datos de la prueba se anotan en `transferencia.py` y se verifican con `python verificar_transferencia.py`.

## Antes de sentar a nadie

1. Elige a una persona que no conozca el proyecto: otro estudiante, un colega, un familiar con computador. Ideal: que
   tenga Python 3.12 instalado y 45 minutos libres.
2. En tu equipo, sin cambios pendientes, comprueba que lo entregado funciona. Así, si la persona se detiene, no será
   porque el proyecto esté roto:

```
git status --short
python generar_api_md.py --comprobar
python probar_en_frio.py
```

`git status --short` no debe imprimir nada, y los otros dos deben terminar bien. Baja Docker antes con `docker compose down`.

## Las reglas de la sesión

- La persona usa solo el README y `docs/api.md`, sin buscar en el código ni preguntarte.
- Tú no hablas, no señalas la pantalla ni adelantas lo que sigue.
- Si pasan dos minutos sin avance, anotas el momento y le dices que puede preguntar: esa pregunta se cuenta.
- La meta es llegar a la primera respuesta del servicio en 30 minutos o menos y sin ninguna pregunta al autor.
- Anotas lo que ocurre, no lo que quisiste decir en el documento. Una frase dicha en voz alta es una observación que
  desaparece: si el documento no lo dice, no ayudes, anótalo.

## Las seis tareas

Cronometra desde que la persona clona el repositorio.

| Tarea | Cómo sabe que terminó |
|---|---|
| 1. Poner el servicio en marcha, con Docker o sin él | `/salud` responde `"estado": "ok"` |
| 2. Calcular si un proyecto de oficinas de 1500 m² es edificio de uso público | Obtiene `"uso_publico": true` |
| 3. Hacer una consulta sobre el informe favorable | Obtiene `"estado": "borrador_pendiente"` y un folio |
| 4. Decidir sobre ese borrador, con el folio | Obtiene `aprobado` o `rechazado` |
| 5. Provocar un error a su elección | Entiende qué recibió y por qué |
| 6. Hacer dos preguntas propias | Sabe si la respuesta es correcta |

## Cómo anotar

Una observación por cada vez que la persona se detiene, aunque no haya preguntado nada. Para cada una, anota:
cuándo pasó, qué hizo y qué obtuvo, y si te tuvo que preguntar.

## Cómo clasificar lo que pasó

Pregúntate en este orden; la causa decide qué se hace.

| Pregunta | Causa | Qué se hace |
|---|---|---|
| ¿Falta algo en el documento, o dice algo equivocado? | documentacion | Se corrige el documento y se comprueba que el cambio está |
| ¿Depende del equipo de quien prueba y era previsible? | entorno | Se agrega al documento la alternativa que funciona |
| ¿Esperaba algo que el proyecto nunca prometió? | expectativa | Se aclara en el documento lo que sí promete |
| ¿El producto no hace lo que una persona razonable esperaría? | producto | Se declara como limitación (LIM-05 en adelante), con su efecto y lo que se decidió |

`docs/api.md` no se edita a mano: se genera. Los arreglos van en `ejemplos_api.py` o en `generar_api_md.py`, después
se regenera con `python generar_api_md.py` y se comprueba con `--comprobar`.

## Después de la sesión

1. Llena `transferencia.py`: el nombre de la persona en `LECTOR`, la pasada en `PASADAS` y cada observación en
   `OBSERVACIONES` (el formato está al inicio de ese archivo).
2. Aplica los arreglos y escribe, en cada observación, la frase que debe aparecer cuando el arreglo está hecho.
3. Si algo es del producto, agrégalo a `docs/limitaciones.md` como LIM-05 y apunta el riesgo de `riesgos.py` que lo
   cubra (o amplíalo). Regenera con `python riesgos.py --escribir`.
4. Escribe el registro y verifícalo:

```
python registrar_transferencia.py --escribir
python verificar_transferencia.py
```

5. Pide una segunda pasada, de preferencia con otra persona, hasta cumplir la meta. Solo la segunda pasada comprueba
   que los arreglos funcionan.
