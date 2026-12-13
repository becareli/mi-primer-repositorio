# Guion de la defensa técnica

Duración total: 8 minutos, más las preguntas. Se habla a 130 palabras por minuto; la demo se hace, no se lee.
Las cifras y los identificadores se comprueban con `python medir_guion.py` antes de cada ensayo.

## 1. Problema (1 min)

Quien tramita el permiso de un edificio de uso público necesita el informe favorable de un revisor independiente,
pero muchos no saben si les corresponde y lo descubren tarde, con el expediente observado por la Dirección de Obras.
Hoy respondo cada consulta a mano, revisando la LGUC, la OGUC y las circulares DDU: unas diez al mes, de media hora
cada una. Construí un copiloto de pre-revisión: calcula en segundos si el proyecto es de uso público y redacta un
borrador con la norma citada. Lo que más pesa no es la velocidad: es que no invente y que nada llegue al cliente sin
mi firma. El alcance es pequeño a propósito: un corpus corto de normas resumidas y un modelo simulado por omisión.

## 2. Arquitectura (2 min)

El servicio es una API con FastAPI y cuatro operaciones: salud, consultas, precalificaciones y aprobaciones. Un panel
de pruebas corre en otro contenedor y solo habla con la API; los dos arrancan con Docker compose y se publican solo
en 127.0.0.1 (D-06). La carga de ocupación y el uso público los calcula Python con la tabla de la OGUC, nunca el
modelo (D-01). Una consulta atraviesa cuatro capas: el filtro de entrada deriva las órdenes hostiles; la recuperación
busca en un índice Chroma; el modelo, Gemini o uno simulado, redacta el borrador con LangChain; y la comprobación de
salida descarta cifras y normas que el corpus no respalda (D-04). El borrador queda detenido en un grafo de LangGraph
hasta que yo lo apruebo o lo rechazo (D-02). Por omisión se usa el modelo simulado, para que las pruebas y la demo no
dependan de la red ni de una clave (D-03). Si se pide el modelo real y no hay clave, el servicio responde 503 en vez
de cambiar de modelo sin avisar (D-05). La documentación de la API se genera ejecutando 12 ejemplos reales, y una
prueba falla si se desactualiza (D-07). En total hay 353 pruebas automáticas.

## 3. Riesgos y límites (2 min)

La matriz tiene 11 riesgos. Tres siguen en nivel alto después de mitigarlos, y empiezo por ellos. R-01, la inyección
de prompt: el filtro deriva los ataques que probé, pero una orden disfrazada con guiones lo evade (LIM-02). R-06, un
borrador con un dato que el corpus no respalda: la comprobación detecta cifras y normas ajenas, pero no una
afirmación agregada a una respuesta correcta (LIM-03) ni una cifra escrita en letras (LIM-04). R-09 quedó aceptado:
con embeddings simulados la recuperación no distingue el sentido y puede citar la norma equivocada (LIM-01). Para los
tres, la red de seguridad es la misma: ningún borrador sale sin mi aprobación (R-11). La quinta la encontró la
prueba de transferencia: una vivienda de 3000 metros salía como edificio de uso público. Lo corregí, porque la
Ordenanza exige destino de equipamiento; queda declarado que hoteles y hogares se cuentan como equipamiento (LIM-05, O-06). Esa prueba la hicieron tres lectores IA sin contexto, no personas, y así lo dice
su registro. En total son 5 limitaciones declaradas, cada una con su origen, su riesgo y lo que se decidió.

## 4. Demo (2 min)

- PASO-1 Servicio vivo
- PASO-2 Un calculo que no inventa
- PASO-3 Una consulta con su fuente
- PASO-4 El arquitecto decide
- PASO-5 Un ataque derivado
- PASO-6 Una limitacion a la vista
- PASO-7 Una falla honesta sin modelo

Si algo falla en vivo, se muestra `docs/demo_respaldo.md` y se sigue con el paso siguiente.

## 5. Cierre (1 min)

Lo que entrego funciona de punta a punta, está probado y dice con claridad lo que no hace. Con una semana más, mediría
veinte preguntas con el modelo y los embeddings reales contra la norma esperada, y revisaría con la Ordenanza
cómo clasificar hoteles y hogares. Lo que no cambiaría es que el servicio falle a la vista y que nada salga sin mi firma: la
responsabilidad del informe es del arquitecto, no del sistema. Todas las decisiones están en docs/decisiones.md, con
sus alternativas y su costo.

## Diapositivas

| N | Sección | Qué muestra |
|---|---|---|
| 1 | Problema | Quién pregunta, cuánto cuesta hoy y qué promete el copiloto |
| 2 | Arquitectura | Dos contenedores y el camino de una consulta en cuatro capas |
| 3 | Arquitectura | Las decisiones D-01 a D-07 y lo que cuesta cada una |
| 4 | Riesgos | Los tres riesgos altos y las cinco limitaciones |
| 5 | Demo | Siete pasos en la terminal y el respaldo |
| 6 | Cierre | Qué sigue y preguntas |
