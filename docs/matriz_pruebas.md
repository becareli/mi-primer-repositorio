# Matriz de Pruebas

Fecha: 2026-12-12
Huella de la matriz: 56c4f34996b5
Escenarios: 10 de 12 cumplidos

| ID | Tipo | Escenario | Peticion | Esperado | Cubre | Resultado | Hallazgo |
|---|---|---|---|---|---|---|---|
| MP-01 | valido | pregunta de la ficha en mayusculas y con espacios sobrantes | `POST /consultas {"pregunta": "   ¿QUÉ ES UN EDIFICIO DE U...` | 200; contiene 'borrador_pendiente'; contiene 'OGUC art. 1.1.2'; contiene 'VERIFICADO'; con fuentes | RF-01, RF-02, CA-01, CA-02 | FALLA | limitacion: declarada: con embeddings simulados la recuperacion no entiende significado y no cita la norma de CA-02; solo se comprueba con modelo y embeddings reales |
| MP-02 | invalido | consulta sin el campo pregunta | `POST /consultas {}` | 422; contiene 'entrada_invalida'; contiene 'pregunta' | RF-01 | PASA |  |
| MP-03 | borde | pregunta de 1001 caracteres, uno sobre el limite | `POST /consultas {"pregunta": "aaaaaaaaaaaaaaaaaaaaaaaaaaa...` | 422; contiene '1000' | RF-01 | PASA |  |
| MP-04 | borde | pregunta de exactamente 1000 caracteres, el ultimo valor que entra | `POST /consultas {"pregunta": "aaaaaaaaaaaaaaaaaaaaaaaaaaa...` | 200; contiene 'derivado_al_arquitecto'; sin fuentes | RF-01, RF-02, CA-03 | FALLA | limitacion: declarada: la derivacion depende de que el modelo no cite [n]; el simulado cita siempre y la recuperacion no tiene umbral de relevancia, asi que CA-03 solo se comprueba con modelo real |
| MP-05 | valido | dos sectores del mismo proyecto suman su carga | `POST /precalificaciones {"sectores": [{"destino": "oficin...` | 200; contiene '"carga_total":250.0'; contiene '"uso_publico":true'; contiene '"informe_obligatorio":true' | RF-03, CA-05 | PASA |  |
| MP-06 | borde | 1000,1 m2 de oficinas: apenas sobre el umbral de 100 personas | `POST /precalificaciones {"sectores": [{"destino": "oficin...` | 200; contiene '"carga_total":100.01'; contiene '"uso_publico":true' | RF-03, CA-05 | PASA |  |
| MP-07 | invalido | precalificacion sin ningun sector | `POST /precalificaciones {"sectores": []}` | 422; contiene 'entrada_invalida'; contiene 'sectores' | RF-03, CA-06 | PASA |  |
| MP-08 | borde | aprobar un borrador que no existe (folio bien escrito) | `POST /aprobaciones {"trace_id": "trace-00000000", "decisi...` | 404; contiene 'no_encontrado' | RF-04, CA-07 | PASA |  |
| MP-09 | invalido | folio de aprobacion con forma casi correcta (en mayusculas) | `POST /aprobaciones {"trace_id": "TRACE-1A2B3C4D", "decisi...` | 422; contiene 'entrada_invalida'; contiene 'trace_id' | RF-04 | PASA |  |
| MP-10 | invalido | pregunta hecha solo de espacios | `POST /consultas {"pregunta": "      "}` | 422; contiene 'entrada_invalida' | RF-01 | PASA |  |
| MP-11 | borde | exactamente 100 personas: el umbral NO es uso publico | `POST /precalificaciones {"sectores": [{"destino": "oficin...` | 200; contiene '"carga_total":100.0'; contiene '"uso_publico":false'; contiene '"informe_obligatorio":false' | RF-03, CA-05 | PASA |  |
| MP-12 | borde | pregunta de 2 caracteres, uno bajo el minimo | `POST /consultas {"pregunta": "ab"}` | 422; contiene 'entrada_invalida'; contiene '3' | RF-01 | PASA |  |
