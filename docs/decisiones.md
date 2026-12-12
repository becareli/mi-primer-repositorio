# Decisiones de arquitectura

Cada decisión dice qué se decidió, por qué, qué se descartó y qué cuesta. El README las resume; aquí está el detalle.
Los identificadores no se reutilizan: si una decisión cambia, se marca como reemplazada y se crea una nueva.

## D-01 Las cuentas viven en Python, no en el modelo

- **Estado:** vigente
- **Contexto:** La carga de ocupación decide si un proyecto es edificio de uso público y si el informe favorable es
  obligatorio. Un error de cálculo cambia una obligación legal.
- **Decisión:** La carga y el uso público se calculan en `src/carga_ocupacion.py` con la tabla del Art. 4.2.4 de la OGUC;
  el modelo solo lee documentos y redacta.
- **Alternativas descartadas:** Pedirle la cuenta al modelo: puede inventar una cifra y no da siempre el mismo resultado.
  Una hoja de cálculo aparte: nadie la ejecutaría junto con el servicio ni la probaría con él.
- **Costo:** Cada destino nuevo hay que agregarlo a mano a la tabla, y el servicio no cubre un destino que la tabla no tenga.

## D-02 El arquitecto aprueba cada borrador

- **Estado:** vigente
- **Contexto:** El servicio es una pre-revisión: la firma y la responsabilidad como revisor independiente son del
  arquitecto, no del sistema.
- **Decisión:** El grafo se detiene hasta que el arquitecto decide en `POST /aprobaciones` (RF-04). Solo un borrador
  aprobado queda en `bandeja_salida/`.
- **Alternativas descartadas:** Enviar la respuesta directamente al cliente: nadie respondería por un error. Aprobar solo
  los borradores dudosos: exige confiar en una señal de duda que el simulado no entrega.
- **Costo:** Cada consulta consume tiempo del arquitecto y ninguna respuesta llega sola al cliente.

## D-03 Modelo simulado por omisión

- **Estado:** vigente
- **Contexto:** Las pruebas, las demostraciones y la instalación de una persona nueva no pueden depender de un servicio
  externo ni de una clave que cuesta dinero.
- **Decisión:** `SERVICIO_SIMULADO=1` en `.env.example` usa un modelo y embeddings simulados. El modelo real se activa con
  `MODELO=real` y una `GEMINI_API_KEY` propia.
- **Alternativas descartadas:** Exigir siempre el modelo real: impide ejecutar el proyecto sin clave. Grabar respuestas
  reales y repetirlas: se desactualizan y ocultan cambios en el corpus.
- **Costo:** Con embeddings simulados la recuperación no entiende significado: no cita la norma correcta ni deriva por
  falta de cobertura. Lo declara LIM-01.

## D-04 Defensa en capas, no solo un prompt

- **Estado:** vigente
- **Contexto:** Una instrucción en el prompt no obliga al modelo, y un solo filtro se evade. Una orden escondida en un
  fragmento del manual también puede llegar al modelo.
- **Decisión:** Un filtro revisa la entrada, otro los fragmentos recuperados y otro la salida; además se bloquea el
  borrador con cifras, normas o citas que lo recuperado no respalda. Los registros guardan largos y huellas, nunca el
  texto de la pregunta.
- **Alternativas descartadas:** Solo instrucciones en el prompt: el modelo puede ignorarlas. Solo un filtro de entrada:
  una orden en un fragmento lo atraviesa.
- **Costo:** Las reglas leen palabras: no ven una orden disfrazada ni una afirmación sutil o una cifra en letras. Lo
  declaran LIM-02, LIM-03 y LIM-04.

## D-05 Fallar a la vista

- **Estado:** vigente
- **Contexto:** Si el modelo real no está disponible, contestar en silencio con otro haría creer que se lee una respuesta
  real cuando no lo es.
- **Decisión:** Con `MODELO=real` y sin modelo disponible, el servicio responde 503. El respaldo solo actúa con
  `PERMITIR_RESPALDO=1`, y `/salud` dice cuál modelo atiende.
- **Alternativas descartadas:** Caer siempre al simulado: oculta fallos y entrega respuestas que nadie pidió. Reintentar
  sin límite: cuelga la petición y gasta cuota.
- **Costo:** Si Gemini cae, el servicio no responde hasta que vuelva, y el cliente real de respaldo aún no está
  integrado (ver `docs/respaldos.md`).

## D-06 Dos contenedores y puertos solo en 127.0.0.1

- **Estado:** vigente
- **Contexto:** La interfaz es un panel de pruebas y no debe poder tocar el modelo ni la clave. Además, el servicio aún
  no tiene autenticación.
- **Decisión:** `api` e `interfaz` son dos servicios de `compose.yaml`; la interfaz solo llama a la API por la red
  interna y ambos puertos se publican únicamente en el equipo local.
- **Alternativas descartadas:** Una sola imagen con todo: la interfaz heredaría el acceso a la clave. Publicar los puertos
  en toda la red: cualquiera podría usar el servicio sin control.
- **Costo:** Dos imágenes que mantener, un arranque que espera a que la API esté sana, y para usarlo desde otro equipo hay
  que cambiar `compose.yaml` y proteger el acceso.

## D-07 La documentación de la API se genera y se comprueba

- **Estado:** vigente
- **Contexto:** Un documento escrito a mano se desactualiza sin que nadie lo note, y quien llega después no sabe en cuál
  confiar.
- **Decisión:** `docs/api.md` se genera ejecutando ejemplos contra el servicio, y `python generar_api_md.py --comprobar`
  avisa si está viejo.
- **Alternativas descartadas:** Escribirlo a mano. Usar solo `/docs` de FastAPI: no explica los casos, los errores ni
  los destinos válidos.
- **Costo:** Cada operación nueva exige al menos un ejemplo en `ejemplos_api.py`, y lo que no sale del contrato, como los
  campos de `/salud`, se escribe a mano allí.
