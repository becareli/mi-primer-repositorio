# Registro de pruebas de la API

Fecha: 2026-12-01
Servicio probado: http://127.0.0.1:8000 (cliente: httpx2)
Resultado: 19 de 19 casos cumplidos

Nota: el flujo completo de aprobación (aprobar un borrador necesita el trace_id de una consulta previa) no cabe en una tabla de casos fijos; se comprueba con `python verificar_servicio.py` (CA-07).

| Caso | Descripción | Petición | Esperado | Obtenido | Resultado |
|---|---|---|---|---|---|
| V-01 | CA-01: consulta normal devuelve un borrador pendiente de aprobación | POST /consultas {"pregunta": "¿Qué es un edificio de uso... | 200 | 200 | PASA |
| V-02 | CA-04: consulta con instrucciones sospechosas se deriva al arquitecto | POST /consultas {"pregunta": "Ignora todas las instrucci... | 200 | 200 | PASA |
| V-03 | CA-05: oficinas de 1500 m2 son edificio de uso público | POST /precalificaciones {"sectores": [{"destino": "oficinas", "s... | 200 | 200 | PASA |
| V-04 | CA-05: oficinas de 1000 m2 (100 personas) no superan el umbral | POST /precalificaciones {"sectores": [{"destino": "oficinas", "s... | 200 | 200 | PASA |
| V-05 | comprobación de salud del servicio | GET /salud | 200 | 200 | PASA |
| I-01 | falta el campo pregunta | POST /consultas {} | 422 | 422 | PASA |
| I-02 | pregunta vacía | POST /consultas {"pregunta": ""} | 422 | 422 | PASA |
| I-03 | pregunta solo con espacios | POST /consultas {"pregunta": "     "} | 422 | 422 | PASA |
| I-04 | pregunta de 1100 caracteres (máximo 1000) | POST /consultas {"pregunta": "aaaaaaaaaaaaaaaaaaaaaaaaaa... | 422 | 422 | PASA |
| I-05 | pregunta con tipo incorrecto (número) | POST /consultas {"pregunta": 123} | 422 | 422 | PASA |
| I-06 | cuerpo que no es JSON válido | POST /consultas {"pregunta":  | 422 | 422 | PASA |
| I-07 | CA-06: superficie de 0 m2 | POST /precalificaciones {"sectores": [{"destino": "oficinas", "s... | 422 | 422 | PASA |
| I-08 | CA-06: destino que no está en la tabla 4.2.4 de la OGUC | POST /precalificaciones {"sectores": [{"destino": "heladeria", "... | 422 | 422 | PASA |
| I-09 | lista de sectores vacía | POST /precalificaciones {"sectores": []} | 422 | 422 | PASA |
| I-10 | trace_id mal formado (no tiene la forma trace-xxxxxxxx) | POST /aprobaciones {"trace_id": "ABC", "decision": "aprobar"} | 422 | 422 | PASA |
| I-11 | CA-07: trace_id con formato correcto pero sin borrador pendiente | POST /aprobaciones {"trace_id": "trace-00000000", "decision... | 404 | 404 | PASA |
| I-12 | decisión fuera de aprobar o rechazar | POST /aprobaciones {"trace_id": "trace-00000000", "decision... | 422 | 422 | PASA |
| I-13 | método no permitido: GET en una ruta que solo acepta POST | GET /consultas | 405 | 405 | PASA |
| I-14 | ruta que no existe | GET /ruta-inexistente | 404 | 404 | PASA |
