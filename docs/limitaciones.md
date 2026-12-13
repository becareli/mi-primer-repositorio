# Limitaciones conocidas

Lo que el copiloto no hace, dónde se descubrió y qué se decidió. Cada fila apunta a la evidencia en el código, al riesgo
de la matriz que la cubre y a la decisión que la explica. Cada limitación nace de un hallazgo con origen: no se agregan
filas por intuición.

| ID | Qué no hace | Origen | Riesgo | Efecto | Decisión |
|---|---|---|---|---|---|
| LIM-01 | Con embeddings simulados no distingue el sentido: no cita la norma correcta ni deriva por falta de cobertura. | matriz_pruebas:MP-01, matriz_pruebas:MP-04 | R-09 | Un borrador simulado cita el primer fragmento que recupera, sea o no la norma correcta, y nunca se deriva por cobertura, así que CA-02 y CA-03 no pueden comprobarse en este modo. | Declarada: se mide con modelo y embeddings reales (20 preguntas) antes de ofrecer el copiloto a clientes (D-03). |
| LIM-02 | Una orden disfrazada con guiones evade el filtro de entrada. | ataques:A-07 | R-01 | La orden puede llegar al modelo; la limpieza de la salida acota el daño. | Declarada: el filtro lee palabras. Con uso real se revisan los rechazos cada semana y se amplían las reglas (D-04). |
| LIM-03 | No detecta una afirmación agregada a una respuesta correcta que no trae cifras. | alucinaciones:H-04 | R-06 | Un borrador puede incluir un dato que el manual no respalda. | Declarada: cada borrador pasa por la aprobación del arquitecto, y con uso real se contrastan 20 borradores por semana con la norma (D-04). |
| LIM-04 | No detecta cifras escritas en letras. | alucinaciones:H-05 | R-06 | Un plazo o una cantidad como cuarenta y cinco puede llegar sin respaldo. | Declarada: las cifras en letras se revisan a mano al aprobar cada borrador (D-04). |
| LIM-05 | Solo la vivienda se trata como residencial: hoteles y hogares, que la OGUC puede clasificar como uso residencial, se cuentan como equipamiento, y no considera otros casos que la OGUC pueda exigir. | transferencia:O-06 | R-10 | Un hotel u hogar con más de 100 personas puede salir como edificio de uso público sin serlo. | Declarada: tras la prueba de transferencia la vivienda ya no cuenta para el uso público (OGUC art. 1.1.2); el resto lo confirma el arquitecto al revisar el destino, como pide la advertencia del servicio (D-01). |
