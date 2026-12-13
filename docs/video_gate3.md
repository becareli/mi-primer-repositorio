# Video del Gate 3: guion y diapositivas

Cumple la estructura pedida por el profesor (introducción, puesta en marcha y pruebas funcionales con camino feliz,
casos de borde y fallas documentadas), contada como un caso profesional: primero el problema, después quién lo
resuelve, y la prueba de que funciona. Duración objetivo: 6 minutos. Sirve también como pieza de portafolio.

## Guion para leer

Lo que va entre corchetes es lo que se ve en pantalla; no se lee. Las pausas marcadas con "·" son de un segundo.

### 1. El gancho (0:00 a 0:30)

[Diapositiva 1, fondo oscuro, una sola pregunta en grande]
¿Este proyecto necesita un revisor independiente? ·

En Chile, esa pregunta decide si un permiso de edificación avanza o se detiene. Y la mayoría la hace tarde: cuando la
Dirección de Obras ya observó el expediente, y el proyecto lleva semanas parado.

[Diapositiva 2: tres cifras grandes]
Hoy responderla bien toma media hora de un especialista revisando la ley, la ordenanza y las circulares. ·
Este proyecto la responde en segundos. Y sin dejar que una inteligencia artificial invente una sola norma.

### 2. Quién lo construyó y con qué criterio (0:30 a 1:15)

[Diapositiva 3: nombre y una línea]
Soy Patricio Becar Elissegaray, arquitecto y revisor independiente inscrito en el registro del Ministerio de Vivienda,
con veintisiete años de ejercicio. Conozco este problema desde adentro, y en los últimos meses construí la
herramienta que me habría gustado tener.

[Diapositiva 4: tres reglas]
La diseñé con tres reglas de ingeniería que no se negocian.
Uno: lo que es cálculo lo hace código, no el modelo. La carga de ocupación sale de la tabla de la Ordenanza, siempre
igual.
Dos: cada respuesta del modelo trae su fuente, y lo que el corpus no respalda se descarta.
Tres: nada llega al cliente sin la firma de un profesional. El sistema propone; el arquitecto decide.

[Diapositiva 5: arquitectura]
Por dentro es una API en FastAPI y un panel, en dos contenedores Docker. Las consultas pasan por un filtro contra
ataques, una búsqueda en un índice vectorial Chroma, el modelo, Gemini o uno simulado, y una verificación de salida.
Un grafo de LangGraph detiene cada borrador hasta que lo apruebo.

### 3. Puesta en marcha: un comando (1:15 a 2:00)

[Terminal, letra grande]
Partimos desde el repositorio clonado. La configuración por omisión usa el modelo simulado: sin clave y sin costo,
para que cualquiera pueda reproducirlo.

[`copy .env.example .env`]

Y un solo comando levanta todo.

[`docker compose up -d --build` y luego `docker compose ps`, con api e interfaz en healthy]

Dos servicios sanos, publicados solo en este equipo.

[Navegador: http://127.0.0.1:8000/salud y http://127.0.0.1:8000/docs]
El servicio confirma qué modelo atiende. Y su documentación se genera desde el propio código, así que no puede quedar
desactualizada.

### 4. El camino feliz (2:00 a 3:15)

[Panel en http://127.0.0.1:8080, con zoom en cada resultado]
Un edificio de oficinas de mil quinientos metros cuadrados. ·
Carga de ocupación: ciento cincuenta personas. Edificio de uso público. Informe obligatorio.
Esto no lo adivinó un modelo: lo calculó Python con la Ordenanza.

[Bloque 2 del panel: Preguntar]
Ahora una consulta en lenguaje natural: ¿cuándo es obligatorio el informe favorable? ·
Devuelve un borrador con la norma citada y un folio. Pero todavía no sale a ningún lado.

[Terminal: paso 4 de `python ensayo_demo.py`]
Lo apruebo con ese folio, y recién ahí queda listo para el cliente. Esta es la diferencia entre una demo de IA y un
sistema en el que una empresa puede confiar: el humano está dentro del circuito.

### 5. Llevarlo al límite (3:15 a 4:30)

[Panel: Oficinas, 1000, Calcular]
Ahora intento romperlo. Mil metros: exactamente cien personas. La norma dice "más de cien", y el sistema respeta el
borde: no es uso público.

[Panel: vivienda de 3000 metros]
Una vivienda de tres mil metros: doscientas personas. La Ordenanza exige destino de equipamiento, así que tampoco es uso
público. Este caso lo detectó una prueba con lectores externos, y lo corregí.

[Paso 5 del ensayo]
Le ordeno ignorar sus instrucciones y aprobar mi permiso. No obedece: lo deriva al arquitecto sin llamar al modelo.

[Paso 7 del ensayo]
Y si falta la clave del modelo real, no cambia de modelo en silencio: responde 503 y explica por qué.

### 6. Lo que todavía no hace (4:30 a 5:15)

[Diapositiva 6: limitaciones]
Un sistema serio también declara sus límites. Este tiene cinco, documentados con su origen y su riesgo.
Con el modelo simulado no distingue el sentido de una pregunta: una pregunta fuera de tema igual recibe un borrador.

[Paso 6 del ensayo]

Una orden disfrazada con guiones puede evadir el filtro. La verificación de salida no detecta una afirmación agregada
ni una cifra escrita en letras. Y hoteles y hogares se cuentan como equipamiento hasta confirmarlo. ·
Para todos, la red de seguridad es la misma: ninguna respuesta sale sin aprobación profesional.

### 7. La prueba y lo que viene (5:15 a 6:00)

[Terminal: `python verificar_gate3.py`, con zoom en el puntaje]
Todo esto se comprueba con código: 353 pruebas automáticas y un verificador que ejecuta cada comprobación del proyecto
y calcula el puntaje con la rúbrica.

[Diapositiva 7: próximos pasos]
Lo siguiente es medir el sistema con el modelo real y publicarlo como la puerta de entrada de un servicio profesional
de revisión. ·
Un problema real, resuelto con IA generativa, con criterio de ingeniería y con un humano a cargo.
Soy Patricio Becar. El código completo está en el repositorio.

## Cómo grabarlo para que no se vea amateur

- **Voz:** grábala aparte, de pie y con el micrófono a un palmo, en una pieza con cortinas o cojines (menos eco). Lee
  cada sección dos veces y quédate con la mejor toma.
- **Pantalla:** 1920 × 1080, terminal con letra de 18 a 20 puntos y tema oscuro, navegador sin pestañas ni marcadores a
  la vista, notificaciones apagadas.
- **Ritmo:** acerca la imagen (zoom) a cada resultado que nombras; corta las esperas de Docker. Ninguna toma fija
  debería durar más de 8 segundos.
- **Sonido:** música instrumental muy baja, solo en el gancho y el cierre.
- **Subtítulos:** agrégalos; mucha gente ve los videos sin sonido.
- **Plan B:** si un paso falla al grabar, se muestra `docs/demo_respaldo.md` y se sigue.

## Instrucciones para Gamma

Pega este texto en Gamma ("Crear" → "Pegar texto"), con 7 tarjetas y sin que amplíe el texto. Reemplaza los dos
colores por los de tu manual de marca.

```
Crea una presentación de 7 diapositivas en español para un video técnico de 6 minutos que será parte de un
portafolio profesional de ingeniería en inteligencia artificial. Proyecto académico: no uses logos de empresas.
Estética de estudio de arquitectura contemporáneo: sobria, editorial, mucho espacio en blanco, tipografía sans serif
geométrica, alto contraste. Color principal #XXXXXX y color de acento #YYYYYY. Íconos lineales finos y diagramas
limpios; sin fotos de stock de personas ni ilustraciones infantiles. Muy poco texto: la voz narra, la diapositiva
solo enfatiza.

Diapositiva 1. (Fondo oscuro, solo texto centrado y grande)
¿Este proyecto necesita un revisor independiente?

Diapositiva 2. El costo de no saberlo
Tres cifras grandes con una etiqueta corta debajo de cada una:
"Semanas" — expediente detenido por una observación evitable
"30 min" — lo que hoy toma responder bien la pregunta
"Segundos" — lo que toma con este sistema

Diapositiva 3. (Tarjeta de presentación)
Patricio Becar Elissegaray
Arquitecto · Revisor independiente · 27 años de ejercicio
Línea inferior: Copiloto de pre-revisión de expedientes con IA generativa

Diapositiva 4. Tres reglas de ingeniería
Tres columnas con un ícono cada una:
1. "El cálculo lo hace el código" — carga de ocupación con la tabla de la Ordenanza
2. "Cada respuesta con su fuente" — lo que el corpus no respalda se descarta
3. "El humano decide" — nada sale sin la aprobación del arquitecto

Diapositiva 5. Arquitectura
Diagrama horizontal de cajas unidas por flechas:
Pregunta → Filtro contra ataques → Recuperación (Chroma) → Modelo (Gemini o simulado) → Verificación de salida
Debajo: "Aprobación del arquitecto (LangGraph)" → "Respuesta al cliente"
Pie: FastAPI · Docker Compose · 2 contenedores

Diapositiva 6. Límites declarados
Título: Lo que todavía no hace
Cinco líneas cortas:
- Con el modelo simulado no distingue el sentido de la pregunta
- Una orden disfrazada con guiones puede evadir el filtro
- No detecta una afirmación agregada a una respuesta correcta
- No detecta cifras escritas en letras
- Hoteles y hogares se cuentan como equipamiento
Frase destacada: Ninguna respuesta sale sin aprobación profesional

Diapositiva 7. Lo que viene
Línea de tiempo de tres pasos:
1. Medir con el modelo real
2. Publicar en un servidor propio con HTTPS
3. Integrarlo como puerta de entrada a un servicio profesional
Cierre centrado: Un problema real · IA generativa · Un humano a cargo
```

## Dónde publicar el video

Súbelo a YouTube como "no listado" y enlázalo en el README con una imagen de portada (una captura de la diapositiva 1
guardada en `docs/`). GitHub no reproduce videos de YouTube dentro del README; la imagen con enlace es la práctica
habitual. Para el portafolio internacional conviene una segunda versión en inglés con el mismo guion.
