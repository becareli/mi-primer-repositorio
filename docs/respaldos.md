# Componentes de respaldo

Un respaldo es una herramienta para seguir trabajando cuando una pieza real no está lista. No es una forma de ocultar el problema.

| Pieza incompleta | Respaldo | Mismo contrato | Cómo se activa | Cómo se ve | Condición de retiro |
|---|---|---|---|---|---|
| Modelo real (Gemini) | `ModeloRespaldo` en `servicio/respaldo.py` | `invoke(mensajes)` devuelve un objeto con `.content` de texto y, si informa tokens, `.usage_metadata` con enteros; tiene `.nombre`. Las pruebas de contrato de `tests/parciales/test_respaldo.py` se ejecutan contra el simulado, el respaldo y el real | Solo con `MODELO=real` y `PERMITIR_RESPALDO=1` puestos a propósito; sin el permiso, un modelo real no disponible produce un error 503 | `GET /salud` de la API dice `"modelo_activo": "respaldo"`; el registro de ejecución lo declara en su tabla de componentes y en "Qué no se probó" | Cuando exista una clave de Gemini y las tres pruebas de contrato del modelo real dejen de omitirse y pasen, y una ejecución de los escenarios con `MODELO=real` cumpla lo que anota la bitácora |

## Reglas de este proyecto

- El respaldo **nunca se activa solo**: si se pide el modelo real, no hay clave y no se permitió el respaldo, el servicio falla a la vista (`/salud` responde 503 y `docker compose up --wait` termina con error).
- Toda ejecución que use el respaldo lo **declara** en su registro, y la cifra de escenarios cumplidos se atribuye al respaldo, no al modelo real.
- El respaldo **se retira** cuando se cumple la condición de la tabla. Con el modelo simulado a propósito (el modo normal de este proyecto) no hace falta ningún respaldo.

## Cómo se prueba

1. Modo normal: `docker compose up -d --wait`. `GET /salud` dice `"modelo_activo": "simulado"`.
2. Modelo real sin clave y sin permiso: `MODELO=real` → `/salud` responde 503 con `"modelo_activo": "ninguno"`.
3. Modelo real sin clave y con permiso: `MODELO=real` y `PERMITIR_RESPALDO=1` → `/salud` dice `"modelo_activo": "respaldo"`.

## Qué no cubre

El respaldo no demuestra nada sobre Gemini: sus respuestas son las del modelo simulado. Una cifra de escenarios cumplidos con el respaldo valida el recorrido (interfaz, red, API, filtros, errores), no la calidad de un modelo real.
