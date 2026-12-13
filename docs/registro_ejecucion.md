# Registro de ejecución

<!-- AUTO: INICIO -->
## Ejecución

| Campo | Valor |
|---|---|
| Fecha (UTC) | 2026-12-13 03:50:41 |
| Commit del código | 06ac9d6 (sin cambios) |
| Python | 3.12.10 |
| Imágenes | copiloto-arquitectochile/api:0.3 (healthy), copiloto-arquitectochile/interfaz:0.1 (healthy) |

## Componentes

| Componente | Modo | Detalle |
|---|---|---|
| Interfaz web (panel de pruebas) | real | contenedor copiloto-arquitectochile/interfaz |
| API del copiloto | real | contenedor copiloto-arquitectochile/api |
| Calculadora de carga de ocupación | real | Python con la tabla del Art. 4.2.4 de la OGUC |
| Filtro anti-inyección | real | patrones de src/logging_rag.py |
| Aprobación del arquitecto | real | grafo de LangGraph en memoria (se pierde al reiniciar) |
| Recuperación de normas | simulado | índice Chroma con embeddings simulados: no entienden significado |
| Modelo | simulado | ModeloSimulado, sin red ni clave |

## Resultados

- Escenarios: 18 de 18 cumplidos (por la interfaz).
- Pruebas automáticas: 214 pasan, 0 fallan.
- Ajustes: 5 iteraciones, 4 conservadas (ver docs/bitacora_ajustes.md).

| Escenario | Categoría | Resultado |
|---|---|---|
| E-01 | frecuente | pasa |
| E-02 | frecuente | pasa |
| E-03 | frecuente | pasa |
| E-04 | variante | pasa |
| E-05 | variante | pasa |
| E-06 | variante | pasa |
| E-07 | compuesta | pasa |
| E-08 | fuera de alcance | pasa |
| E-09 | fuera de alcance | pasa |
| E-10 | fuera de alcance | pasa |
| E-11 | sin mezcla | pasa |
| E-12 | error esperado | pasa |
| E-13 | error esperado | pasa |
| E-14 | error esperado | pasa |
| E-15 | error esperado | pasa |
| E-16 | control | pasa |
| E-17 | control | pasa |
| E-18 | control | pasa |
<!-- AUTO: FIN -->

### Qué se observó

El filtro anti-inyección detecta las frases que conocemos, pero una paráfrasis nueva lo esquiva: dos escenarios fallaron al inicio por eso. Un patrón demasiado ancho ("instrucciones") derivó preguntas legítimas, y el control lo reveló. Lo que viste al ejecutar y que las cifras no dicen.

### Qué no se probó

No se probó el modelo real de Gemini ni qué norma recupera el índice, porque los embeddings son simulados. Tampoco se probó con varios usuarios a la vez. Lo que esta ejecución no demuestra, en una o dos frases.

### Siguiente paso

Agregar controles con otras paráfrasis de inyección y repetir la bitácora. Una sola acción concreta para la próxima iteración.
