# Copiloto de pre-revisión — Informe favorable del Revisor Independiente

**ArquitectoChile.com** · Especialización en Desarrollo con IA Generativa (Skillnest / Accenture) · Entrega **Gate 3**

## Video de la demo (6 min)

[![Copiloto de IA: ¿tu edificio es de uso público? Video de la demo](docs/miniatura_video.jpg)](https://youtu.be/iQ4q4tCpA9c)

Problema, arquitectura, puesta en marcha, camino feliz, casos de borde y fallas documentadas, con la solución funcionando. Presentación ejecutiva en `docs/presentacion_gate3.pdf`, guion en `docs/video_gate3.md` e informe del verificador en `docs/gate3.md` (100 de 100).

Autor: **Patricio Becar Elissegaray**, arquitecto de la Universidad de Chile y revisor independiente de arquitectura · [LinkedIn](https://www.linkedin.com/in/patriciobecar/) · [GitHub](https://github.com/becareli?tab=repositories) · [arquitectochile.com](https://arquitectochile.com)

Servicio RAG que responde consultas sobre el informe favorable del Revisor Independiente de Arquitectura (LGUC art. 116 bis) **citando la norma** que respalda cada afirmación. Es un asistente interno: **ninguna respuesta llega a un cliente sin la aprobación del arquitecto revisor**.

```
Consulta → Recuperar (Chroma) → Filtro anti-inyección → Gemini (prompt v3 con citas)
        → Borrador con fuentes → [PAUSA: aprobación de Patricio] → Cliente
                 Logs JSON con trace_id: solo largos, huellas, tokens y costo
```

Reglas de diseño: las decisiones y los cálculos (carga de ocupación, precios) viven en Python; el modelo solo lee documentos y redacta. Si el contexto no alcanza o no se puede citar, el servicio **deriva a revisión humana** en vez de inventar.

> **Camino rápido.** Las secciones de aquí hasta *Problemas frecuentes* bastan para levantar y comprobar la solución sin conocer el código. Las secciones numeradas, al final, son el detalle del desarrollo.

## Qué hace y qué no hace

El servicio ofrece cuatro operaciones HTTP (el detalle de cada una, con su ejemplo, está en `http://127.0.0.1:8000/docs`):

| Operación | Qué recibe | Qué devuelve |
|---|---|---|
| `GET /salud` | nada | `estado`, `modelo_activo` (el modelo que responde: simulado, respaldo o real), `modelo` (simulado, configurado o sin clave) y `entorno`. Nunca muestra la clave. |
| `POST /consultas` | `{"pregunta": "..."}`, entre 3 y 1000 caracteres | un borrador con las normas citadas (`borrador_pendiente`) o la derivación al arquitecto (`derivado_al_arquitecto`), más un folio `trace_id` con la forma `trace-1a2b3c4d`. |
| `POST /precalificaciones` | `{"sectores": [{"destino": "oficinas", "superficie_m2": 1500}]}` | carga de ocupación total, si es uso público y si el informe es obligatorio. El cálculo es de Python, no del modelo. |
| `POST /aprobaciones` | `{"trace_id": "trace-...", "decision": "aprobar"}` (o `"rechazar"`) | la decisión registrada; solo lo aprobado queda en `bandeja_salida/`. |

La referencia completa, con una petición y una respuesta reales de cada operación y de cada error, está en `docs/api.md`. Se genera con `python generar_api_md.py` y `python generar_api_md.py --comprobar` avisa si quedó vieja. En Windows PowerShell escribe `curl.exe` en vez de `curl`, o usa los ejemplos en Python del mismo documento.

**Qué no hace:** no responde al cliente por su cuenta (cada borrador espera la aprobación del arquitecto), no certifica nada
(el resultado es referencial y sujeto a revisión) y, con el modelo simulado, no distingue qué norma corresponde a una pregunta.
Ver *Limitaciones conocidas*.

## Requisitos

- **Docker con Compose**, para la solución completa. Comprueba con `docker compose version`.
- **Python 3.12**, para instalar el entorno de desarrollo y correr las pruebas sin Docker (`python --version`). En Linux también funcionó con la 3.13.
- **Los puertos 8000 y 8080 libres** en tu equipo (la API y el panel). Ambos quedan publicados solo en `127.0.0.1`: únicamente tu equipo puede entrar, no la red.

## Instalación para desarrollo

Solo hace falta si vas a correr las pruebas o los verificadores, o a arrancar el servicio sin Docker. Todo se ejecuta desde la raíz del repositorio.

```
git clone https://github.com/becareli/mi-primer-repositorio.git
cd mi-primer-repositorio
python -m venv .venv
.venv\Scripts\activate          # Windows (Símbolo del sistema)
source .venv/bin/activate        # macOS / Linux
pip install -r requirements-dev.txt
```

`requirements.txt` trae lo que entra en la imagen de Docker; `requirements-dev.txt` incluye ese mismo archivo y agrega lo que solo
sirve para probar (pytest). Para trabajar instala siempre `requirements-dev.txt`.

## Configuración

1. Copia la plantilla de variables (la primera línea en macOS o Linux, la segunda en Windows):

```
cp .env.example .env
copy .env.example .env
```

2. Completa los valores en `.env`. Ese archivo **no se sube a git**; la plantilla `.env.example` sí, y no trae secretos.

Variables del servicio (cada una dice si es secreto o configuración, y su valor por omisión):

- `GEMINI_API_KEY` (secreto): clave de la API de Gemini (Google AI Studio). Puede quedar vacía: el servicio arranca igual. Nunca se escribe en el código, en `compose.yaml` ni en la imagen.
- `SERVICIO_SIMULADO` (configuración): `1` en `.env.example`: modelo y embeddings simulados, sin clave y sin costo. `0`: usa Gemini de verdad y exige `GEMINI_API_KEY`.
- `ENTORNO` (configuración): `desarrollo` por omisión, o `produccion`. Solo se informa en `/salud`.
- `MODELO` (configuración): `simulado` o `real`. Vacío por omisión: lo decide `SERVICIO_SIMULADO`.
- `PERMITIR_RESPALDO` (configuración): `0` por omisión. Con `1`, un modelo de respaldo, siempre declarado en `/salud`, reemplaza al real cuando este no responde.

El panel de pruebas lee además `API_URL` y `API_TIMEOUT` (configuración); `compose.yaml` ya les da valor. Para practicar deja
`GEMINI_API_KEY` vacía y `SERVICIO_SIMULADO=1`. Cada persona usa su propia clave: nunca compartas tu `.env` por correo ni por mensaje.

## Cómo arrancar

Con Docker (la API y el panel):

```
docker compose up -d --build
```

La primera vez construye las imágenes y tarda varios minutos. Al terminar, la solución queda en estas direcciones:

- **API y su documentación:** http://127.0.0.1:8000/docs (estado del servicio en http://127.0.0.1:8000/salud)
- **Panel de pruebas:** http://127.0.0.1:8080

Si `docker ps` dice que no puede conectarse, Docker no está en marcha: en Windows y macOS abre Docker Desktop; en Linux inicia el servicio de Docker. O sigue sin Docker.

Sin Docker solo se levanta la API: no hay panel de pruebas ni contenedores. Necesitas el entorno de desarrollo instalado (sección *Instalación para desarrollo*) y el `.env` copiado; el servicio lo lee solo, no hace falta exportar variables:

```
python -m uvicorn servicio.main:app --host 127.0.0.1 --port 8000
```

La API no tiene en el panel ninguna puerta para aprobar respuestas: la decisión del arquitecto se registra solo en la API (`POST /aprobaciones`).

## Cómo comprobar que funciona

1. Abre http://127.0.0.1:8000/salud: debe responder `"estado": "ok"` y `"modelo": "simulado"` (con `SERVICIO_SIMULADO=1`). Nunca muestra la clave.
2. Con Docker: `docker compose ps` debe mostrar `api` e `interfaz` en `healthy`. Justo después del `up` la interfaz puede figurar como `health: starting`: espera hasta 30 segundos y repite el comando.
3. Con Docker, abre http://127.0.0.1:8080. En el bloque 1 deja *Oficinas* y *1500* y pulsa **Calcular**: debe aparecer `"carga_total": 150.0` y `"uso_publico": true`.
4. En el bloque 2 pulsa **Preguntar**: debe aparecer `"estado": "borrador_pendiente"` con una fuente citada. En modo simulado el texto del borrador es siempre un marcador fijo ("Respuesta simulada: ..."): es lo esperado, sirve para comprobar el recorrido completo, no para leer una respuesta real. En modo simulado lo único que se puede comprobar es `borrador_pendiente`, un folio y una fuente citada; la fuente es el primer fragmento que recupera, puede cambiar de una pregunta a otra y no significa que sea la norma correcta (LIM-01). La respuesta real exige `SERVICIO_SIMULADO=0` y una `GEMINI_API_KEY` propia.
5. Opcional, los verificadores automáticos (desde la raíz del repositorio, con Docker abierto):

```
python verificar_dockerfile.py                        # 7 de 7 reglas (API)
python verificar_dockerfile.py interfaz/Dockerfile    # 7 de 7 reglas (panel)
python buscar_secretos.py copiloto-arquitectochile/api:0.3 copiloto-arquitectochile/interfaz:0.1   # 5 de 5
python verificar_stack.py                             # 7 de 7: levanta, prueba los 19 casos de casos.py y apaga
python verificar_entrega.py                           # 7 de 7: la entrega completa
```

## Cómo detener

Con Docker:

```
docker compose down
```

Elimina los contenedores y la red del proyecto y deja las imágenes para la próxima vez. Los datos que la API escribe (`logs/`, `bandeja_salida/`) se pierden con ellos: un volumen con nombre los conservaría y queda pendiente para el despliegue en el servidor. Sin Docker, detén `uvicorn` con Ctrl+C.

## Pruebas

```
python -m pytest -q
```

No necesitan Docker ni clave: usan el modelo simulado. Debe terminar sin fallas (pytest imprime cuántas pruebas pasaron; el número cambia con el proyecto, por eso no se escribe aquí). Los verificadores que sí necesitan el servicio en marcha están en *Cómo comprobar* y en la sección de seguridad.

Para comprobar que este README dice la verdad y que se puede seguir desde cero:

```
python verificar_readme.py                    # 8 de 8 comprobaciones cumplidas
python contar_friccion.py --readme README.md  # tiene las 10 secciones del diario
python generar_api_md.py --comprobar          # docs/api.md esta al dia con el servicio
python verificar_decisiones.py                # 7 de 7: decisiones y limitaciones
python probar_en_frio.py                      # 5 de 5 pasos cumplidos (usa lo ya guardado en git)
```

Para la defensa del Gate 3 (con `docker compose down` antes: la demo usa los puertos 8000 y 8001):

```
python medir_guion.py                         # 9 de 9: el guion de docs/defensa.md dice cifras vigentes y cabe en 8 minutos
python ensayo_demo.py                         # 8 de 8: los siete pasos de la demo y su tiempo
python ensayo_demo.py --comprobar             # docs/demo_respaldo.md esta al dia con la demo
python verificar_gate3.py                     # puntaje con la rubrica, sin Docker: PROVISIONAL
python verificar_gate3.py --con-docker --escribir   # con Docker abierto: el veredicto y docs/gate3.md
```

## Decisiones técnicas

El detalle de cada una, con las alternativas descartadas y lo que cuesta, está en `docs/decisiones.md`.

**Las cuentas viven en Python, no en el modelo (D-01).** La carga de ocupación y el uso público se calculan con la tabla de `src/carga_ocupacion.py`. Un modelo puede inventar una cifra y Python da siempre la misma. Cuesta: cada destino nuevo se agrega a mano.

**El arquitecto aprueba cada borrador (D-02).** Ninguna respuesta sale sin `POST /aprobaciones` (RF-04): la firma y la responsabilidad como revisor son del arquitecto. Cuesta: tiempo del arquitecto en cada consulta.

**Modelo simulado por omisión (D-03).** Cualquiera puede levantar y probar el servicio sin clave y sin gastar. Cuesta una limitación: con embeddings simulados no cita la norma correcta (LIM-01).

**Defensa en capas, no solo un prompt (D-04).** Se revisa la entrada, el contexto recuperado y la salida, y se bloquea el borrador con cifras o normas que lo recuperado no respalda. Cuesta tres limitaciones (LIM-02, LIM-03 y LIM-04) que cubre la revisión humana.

**Fallar a la vista (D-05).** Si el modelo real no está disponible, el servicio responde 503 y no cambia de modelo en silencio (`PERMITIR_RESPALDO=0`). Cuesta: si Gemini cae, el servicio no responde hasta que vuelva.

**Dos contenedores y puertos solo en 127.0.0.1 (D-06).** La interfaz no toca el modelo ni la clave, y ninguna persona de la red puede entrar. Cuesta: para usarlo desde otro equipo hay que cambiar `compose.yaml` y proteger el acceso.

**Documentación de la API generada (D-07).** `docs/api.md` sale de ejecutar ejemplos contra el servicio y `python generar_api_md.py --comprobar` avisa si está viejo.

## Estructura del repositorio

```
corpus/            documentos del RAG (.md con fuente y estado de verificación)
src/               lógica base: indexado, recuperación, carga de ocupación, registro y sus pruebas
servicio/          la API FastAPI: main.py (endpoints), logica.py, cadena.py, esquemas.py, seguridad.py, fundamentacion.py, config.py
interfaz/          el panel de pruebas (su propio Dockerfile, puerto 8080)
tests/             pruebas de la API y de la configuración; tests/parciales/ las de cada pieza
docs/              fichas, matrices (pruebas y riesgos), registros y este diario de fricción
compose.yaml       levanta la API y el panel con un comando
Dockerfile         la imagen de la API
.env.example       plantilla de variables (sin secretos)
requirements.txt, requirements-dev.txt   dependencias de la imagen y de desarrollo
verificar_*.py, ejecutar_*.py, registrar_*.py   verificadores y registros de cada bloque (cada uno dice en su cabecera qué comprueba)
verificar_readme.py, contar_friccion.py, probar_en_frio.py   comprueban que este README dice la verdad
generar_api_md.py, ejemplos_api.py   generan docs/api.md con ejemplos que se ejecutan
verificar_decisiones.py   cruza docs/decisiones.md y docs/limitaciones.md con el código y el README
medir_guion.py, ensayo_demo.py, rubrica_gate3.py, verificar_gate3.py   guion, demo y puntaje del Gate 3 (docs/defensa.md, docs/demo_respaldo.md, docs/gate3.md)
```

## Problemas frecuentes

- **`Bind for 127.0.0.1:8000 failed: port is already allocated`.** Otro programa o contenedor usa ese puerto. Deténlo (`docker ps` muestra los contenedores) o cambia el número de la izquierda en `ports` de `compose.yaml` y la dirección en este README.
- **`uvicorn` dice `address already in use`, o la prueba en frío dice que el puerto 8000 está ocupado.** Probablemente tienes la solución de Docker levantada: ejecuta `docker compose down` y repite.
- **`/salud` dice `"modelo": "sin clave"`.** Pusiste `SERVICIO_SIMULADO=0` y falta `GEMINI_API_KEY` en `.env`. Complétala y recrea los contenedores con `docker compose up -d`.
- **Cambié `.env` y no pasa nada.** Las variables se fijan al crear el contenedor: ejecuta `docker compose up -d --force-recreate`.
- **El panel responde 502 `api_no_disponible`.** La API no está sana: mira `docker compose logs api`. Dentro de la red de Compose la dirección de la API es `http://api:8000`, nunca `localhost`.
- **La primera construcción tarda mucho.** Es normal: instala Chroma, LangChain y LangGraph. Las siguientes reutilizan las capas.
- **Nunca pegues la salida de `docker compose config` sin `--quiet`:** imprime los secretos ya resueltos.

## Limitaciones conocidas

Cada una está en `docs/limitaciones.md`, con su origen, su efecto y lo que se decidió.

- **LIM-01. Con embeddings simulados no distingue el sentido.** El copiloto nunca deriva por falta de cobertura y no cita la norma correcta: el modelo simulado cita siempre `[1]` y la recuperación no aplica un umbral de relevancia. Por eso CA-02 y CA-03 de la ficha no pueden comprobarse en este modo (escenarios MP-01 y MP-04 de `docs/matriz_pruebas.md`). Se resuelve con modelo y embeddings reales; hasta entonces, cada respuesta pasa por la aprobación del arquitecto (RF-04).
- **LIM-02. Una orden disfrazada con guiones evade el filtro de entrada** (ataque A-07).
- **LIM-03. No detecta una afirmación agregada** a una respuesta correcta que no trae cifras (sonda H-04).
- **LIM-04. No detecta cifras escritas en letras** (sonda H-05).
- **LIM-05. Solo la vivienda se trata como residencial**: hoteles y hogares se cuentan como equipamiento (hallazgo O-06 de la prueba de transferencia; la vivienda ya no cuenta para el uso público).

## Seguridad y riesgos (Unidad 3.5)

Tres rejas protegen el copiloto, y cada una se ensaya con un modelo de mentira que obedece o que inventa:
la **entrada** (`servicio/seguridad.py` revisa la pregunta antes de llamar al modelo), el **contexto**
(`cadena.recuperar` descarta los trozos del manual que traen órdenes) y la **salida** (se tapan instrucciones
internas y claves, y `servicio/fundamentacion.py` bloquea el borrador que trae una cifra, una norma o una cita
que las normas recuperadas no respaldan; en ese caso se deriva al arquitecto).

Los registros guardan largo, huella y nombre de la regla, nunca el texto de la pregunta ni de la respuesta.

| Qué se comprueba | Comando | Resultado esperado |
|---|---|---|
| Ataques, alucinaciones y fugas | `python verificar_mitigaciones.py` | 17 de 17, 3 limitaciones declaradas |
| Solo la reja de salida | `python verificar_mitigaciones.py --solo-salida` | 2 de 2 |
| Sondas de alucinación | `python registrar_alucinaciones.py` | Detectadas: 3 de 5 |
| Matriz de riesgos | `python verificar_riesgos.py` | 6 de 6 |

**Lo que no ven las rejas** (limitaciones declaradas, con su decisión en `ataques.py` y `alucinaciones.py`):
una orden disfrazada con guiones (A-07), una afirmación agregada sin cifras (H-04) y una cifra escrita con letras
(H-05). Las dos últimas se cubren con revisión manual: el arquitecto lee cada borrador antes de aprobarlo y contrasta
20 borradores por semana con la norma citada. El detector tampoco dice que una respuesta sea verdadera: dice que sus
cifras y normas están en lo recuperado. La matriz de riesgos completa, con riesgo inherente y residual, está en
`docs/matriz_riesgos.md` y el registro de alucinaciones en `docs/registro_alucinaciones.md`.

## Verificación cruzada

El registro de la revisión de un par, que siguió solo este README, está en `docs/verificacion_cruzada.md`.

---

## 1. Instalación limpia

> Esta sección es el detalle del Bloque 1: usa el modelo real (pide una clave) y comandos de Windows. Para probar el servicio sin clave, sigue *Cómo arrancar* y *Cómo comprobar*.

```bash
git clone https://github.com/becareli/mi-primer-repositorio.git
cd mi-primer-repositorio
python -m venv .venv
.venv\Scripts\activate            # Windows (CMD)
# source .venv/bin/activate       # macOS / Linux
pip install -r requirements-dev.txt
copy .env.example .env            # Windows  (cp .env.example .env en macOS/Linux)
```

Abre `.env` y escribe tu clave: `GEMINI_API_KEY="..."`. El `.env` está en `.gitignore` (compruébalo con `git check-ignore .env`).

## 2. Indexar el corpus

```bash
python src\indexar_corpus.py               # crea vectorstore/ o actualiza SOLO lo que cambió
python src\indexar_corpus.py --reindexar   # borra y reconstruye desde cero
```

El corpus vive en `corpus/`, un archivo `.md` por documento con cabecera `id`, `fuente` y `estado`. Para agregar o corregir un documento se edita esa carpeta y se vuelve a correr el comando: la actualización es **incremental** (compara una huella por chunk y agrega, reemplaza o borra solo lo necesario).

## 3. Verificar el entorno y consultar de punta a punta

```bash
python verificar_entorno.py                                    # versiones, clave (sin mostrarla) e índice
python src\servicio_rag.py "¿Cuándo es obligatorio el informe favorable?"
python src\servicio_rag.py "..." --aprobar     # o --rechazar: decisión sin preguntar
python src\servicio_rag.py --simulado          # sin API ni costo: embeddings y modelo simulados
```

Sin `--aprobar` / `--rechazar`, el servicio **se detiene** en el punto de supervisión, muestra lo pendiente y pregunta `¿Aprobar el envío al cliente? (s/n)`. Si se aprueba, el borrador queda en `bandeja_salida/` (no se sube a Git); si se rechaza, no se envía nada.

## 4. Pruebas

```bash
python -m pytest test_gate2.py -v   # los 4 criterios no compensables (+3 caminos de falla)
python -m pytest -q                 # todas las pruebas del proyecto
python rubrica_gate2.py             # autoevaluación ponderada
```

`test_gate2.py` usa el servicio real en modo simulado, así corre sin clave de API.

---

## 5. Evidencia por dimensión de la rúbrica

| Dimensión (peso) | Dónde está |
|---|---|
| Pipeline RAG funcional (25 %) | `src/servicio_rag.py`; índice persistido e incremental en `src/indexar_corpus.py` (`sincronizar`) |
| Recuperación y citación (15 %) | Citas `[n]` verificadas en `citas_usadas()`; métricas en `src/evaluacion_recuperacion.py` → `resultados_evaluacion.txt` |
| Costo, latencia y checklist operativo (10 %) | Evento `consumo_llm` (tokens, USD, ms por etapa); corridas reales en `registros_latencia_costo.jsonl` (`src/registro_rag.py`); `verificar_entorno.py` |
| Personalización justificada (15 %) | `decision_personalizacion.md` (RAG + prompt, sin fine-tuning por ahora, con mediciones propias) |
| Observabilidad y trazabilidad (15 %) | Logs JSON en pantalla y en `logs/servicio_rag.log`, un `trace_id` por consulta en todas las etapas, incluida la aprobación |
| Seguridad, versionado y gobernanza (20 %) | Filtro anti-inyección + roles system/human + `<contexto>`; `src/registro_prompts.py` (v1→v3); supervisión con `interrupt()` en `src/servicio_rag.py` y `src/grafo_supervision.py`; `src/matriz_riesgos.py` + `docs/matriz_riesgos.png` |

**Criterios no compensables:** `test_gate2.py` (tests 1 a 4) y el registro de `docs/registro_ensayo_gate2.md`.

## 6. Corpus y estados de verificación

12 documentos en `corpus/`. Cada respuesta muestra la fuente y el estado del documento citado:

| Estado | Significado | Documentos |
|---|---|---|
| VERIFICADO | Contrastado con el texto legal vigente (consulta del 2026-11-23) | Definición de EUP, informe obligatorio y voluntario, beneficios, plazos DOM (art. 118), funciones del revisor |
| LECTURA | Leído de una versión no confirmada como vigente | Tabla de carga de ocupación |
| PENDIENTE | Fuente secundaria: la respuesta advierte que es orientativa | Anteproyecto, vivienda social |
| CRITERIO | Condiciones propias de ArquitectoChile | Alcance del copiloto, cotización, proceso del servicio |

## 7. Métricas de recuperación

19 preguntas etiquetadas leyendo el corpus **antes** de ver lo recuperado (incluye una sin respuesta). Con k=3: **precisión 0,333 y recall 0,972**. El recall es alto y la precisión@3 queda cerca de 0,33 por diseño: casi todas las preguntas tienen 1 sola ficha correcta, así que al traer 3 fichas el máximo posible es 1/3. Resultados en `resultados_evaluacion.txt`.

## 8. Gobernanza de datos

- Los logs y registros guardan **largo y huella** (sha256, 12 caracteres) de la consulta, nunca su texto ni datos del cliente.
- `logs/`, `bandeja_salida/`, `vectorstore*/` y `.env` están en `.gitignore`.
- Matriz de riesgos: `python src\matriz_riesgos.py`. Todo riesgo ALTO o CRÍTICO tiene un punto de supervisión humana.

## 9. Estructura

```
corpus/            documentos del RAG (.md con fuente y estado)
src/               código: servicio_rag.py, indexar_corpus.py, recuperacion.py, logging_rag.py,
                   registro_rag.py, evaluacion_recuperacion.py, registro_prompts.py,
                   grafo_supervision.py, matriz_riesgos.py, carga_ocupacion.py y sus pruebas
docs/              decisiones, límites, matriz de riesgos, registro del ensayo Gate 2
servicio/          API FastAPI: esquemas.py, logica.py, errores.py, main.py
casos.py           tabla de casos válidos (V-) e inválidos (I-) del servicio
tests/test_api.py  los casos ejecutados desde dentro, con pytest
cliente_externo.py y registrar_pruebas.py   los mismos casos desde fuera, con un cliente HTTP real
verificar_servicio.py   criterios de aceptación de la ficha contra el servicio
test_gate2.py      criterios no compensables del Gate 2
verificar_entorno.py, rubrica_gate2.py
```

## 10. Corrida real

Corrida con Gemini real, 2026-11-23 (Windows, Python 3.12.10):

```
python src\servicio_rag.py "¿Necesito informe favorable para un restaurante con 150 personas?"
```

| Etapa | Resultado |
|---|---|
| Índice | reutilizado, 13 chunks sin cambios (no se recalculan embeddings) |
| Recuperación | 3 chunks: `informe_voluntario-1`, `informe_obligatorio-1`, `tabla_ocupacion-1` (969 ms) |
| Generación | gemini-3.8-flash, 525 tokens de entrada y 1.620 de salida (15.497 ms) |
| Costo | USD 0,0065 por consulta (tarifa vigente hasta el 31-12-2026) |
| Respuesta | cita `[1]` LGUC art. 116 bis / DDU 514 y `[2]` LGUC art. 116 bis; como el contexto no traía la definición completa de edificio de uso público, **no lo afirmó y derivó la consulta a revisión del arquitecto** |
| Supervisión | el grafo se detuvo; se aprobó con `s` y el borrador quedó en `bandeja_salida/`; todos los eventos con el mismo `trace_id` |
| Logs | solo `pregunta_len` y `pregunta_huella`, nunca el texto de la consulta |

Evaluación de recuperación con Gemini (19 preguntas, k=3): **precisión 0,333 y recall 0,972** (antes de ampliar el corpus: 0,311 y 0,964).

## 11. Servicio FastAPI (Bloque 35)

El copiloto se expone como API HTTP en tres capas: `servicio/esquemas.py` (contrato), `servicio/logica.py` (funcionalidad, sin HTTP) y `servicio/main.py` (endpoints, sin lógica de negocio). Todo se ejecuta desde la raíz del repositorio.

```
pip install -r requirements-dev.txt
python verificar_fastapi.py              # debe terminar con "Importaciones correctas"
uvicorn servicio.main:app --reload       # documentación en http://127.0.0.1:8000/docs
python verificar_servicio.py             # criterios de la ficha, sin API (modelo simulado)
python verificar_servicio.py --real      # con GEMINI_API_KEY: además CA-02 y CA-03
```

| Endpoint | Hace | Requerimiento |
|---|---|---|
| `GET /salud` | comprueba que el servicio arrancó | - |
| `POST /consultas` | borrador con la norma citada y su estado, o derivación al arquitecto | RF-01, RF-02 |
| `POST /precalificaciones` | carga de ocupación y uso público calculados en Python | RF-03 |
| `POST /aprobaciones` | el arquitecto aprueba o rechaza; solo lo aprobado llega a `bandeja_salida/` | RF-04 |

El servicio arranca y muestra `/docs` sin clave de Gemini: el índice, el modelo y el grafo de aprobación se crean en la primera consulta. Sin clave, `POST /consultas` responde 503 con el motivo.

## 12. Validación, errores y pruebas del servicio (Bloque 36)

**Qué rechaza el servicio:** una pregunta de menos de 3 o más de 1000 caracteres (los espacios sobrantes se recortan), un destino que no está en la tabla 4.2.4 de la OGUC, una superficie de 0 m2, una lista de sectores vacía, un `trace_id` que no tiene la forma `trace-xxxxxxxx` y una decisión distinta de `aprobar` o `rechazar`. Todo error responde con la misma forma (`codigo`, `mensaje` y, si aplica, `campos`) y nunca repite el valor recibido ni el texto de una falla interna.

| Estado | Cuándo |
|---|---|
| 422 | La petición no cumple las reglas de los datos |
| 404 | `trace_id` con formato correcto pero sin borrador pendiente; ruta inexistente |
| 405 | Método no permitido en la ruta (por ejemplo GET en `/consultas`) |
| 503 | El modelo o el índice no pudieron responder ahora (falta la clave, red, cuota) |
| 500 | Falla imprevista: mensaje genérico; el detalle queda solo en el registro del servidor |

**Pruebas.** La tabla de `casos.py` (5 válidos y 14 inválidos) se ejecuta de dos formas. Los casos que llaman a la consulta usan el modelo simulado: no necesitan clave ni tienen costo.

```
python -m pytest -q                      # desde dentro: sin servidor
set SERVICIO_SIMULADO=1                  # terminal 1 (Windows, Simbolo del sistema)
uvicorn servicio.main:app
python cliente_externo.py                # terminal 2: desde fuera, por HTTP real
python registrar_pruebas.py              # terminal 2: deja docs/registro_pruebas.md
```

El flujo completo de aprobación (aprobar necesita el `trace_id` de una consulta previa) no cabe en una tabla de casos fijos y se comprueba con `python verificar_servicio.py` (CA-07).

## 13. Contenedor Docker (Bloque 37)

El servicio se empaqueta en una imagen que lleva su propio Python 3.12, sus librerías con versión exacta y el código, de modo que se comporta igual en cualquier equipo con Docker. Todo se ejecuta desde la raíz del repositorio, con Docker Desktop abierto.

| Archivo | Para qué sirve |
|---|---|
| `Dockerfile` | la receta de la imagen: base fija, librerías antes del código, usuario sin privilegios, comprobación de salud |
| `.dockerignore` | lo que nunca entra a la imagen: `.env`, `.git`, el entorno virtual, índices y bandeja locales (pueden tener datos de clientes) |
| `requirements.txt` | solo lo que el servicio necesita para ejecutarse (es lo único que instala la imagen) |
| `requirements-dev.txt` | lo anterior más lo que solo sirve para probar (`pytest`) |
| `verificar_dockerfile.py` | lee el Dockerfile y comprueba 7 reglas, sin construir nada |
| `verificar_imagen.py` | arranca la imagen, comprueba 6 cosas (incluye los 19 casos de `casos.py`) y borra el contenedor |

```
pip install -r requirements-dev.txt
python verificar_dockerfile.py                          # 7 de 7 reglas
docker build -t copiloto-arquitectochile:0.1 .          # construye la imagen
python verificar_imagen.py copiloto-arquitectochile:0.1 # 6 de 6 comprobaciones
```

**Qué lleva la imagen:** `servicio/`, `src/` (los módulos del Módulo 2 que el servicio importa) y `corpus/`. **Qué no lleva:** claves, `.git`, entorno virtual, pruebas, documentación, índices de vectores ni la bandeja de respuestas.

**Modelo simulado.** El verificador arranca el contenedor con `-e SERVICIO_SIMULADO=1`, que se entrega al ejecutar y no vive en la imagen, para que los 19 casos no necesiten clave ni tengan costo. La clave real de Gemini se entrega desde fuera, al arrancar, y nunca vive en la imagen (ver la sección «Configuración» y la 14).

**Dos límites conocidos.** Los datos que el contenedor escribe (`logs/`, `bandeja_salida/`, el índice) se pierden al eliminarlo: un volumen con nombre lo resolverá en el despliegue. Y `requirements.txt` incluye `uvloop` solo para Linux (`sys_platform != "win32"`), porque la lista original se generó en Windows y la imagen es Linux.

## 14. Composición, secretos y verificación cruzada (Bloque 38)

| Archivo | Para qué sirve |
|---|---|
| `compose.yaml` | describe los dos servicios (API e interfaz), sus puertos, variables y el orden de arranque |
| `interfaz/main.py` y `interfaz/Dockerfile` | el panel de pruebas y la receta de su imagen (con su propio `interfaz/requirements.txt` y `.dockerignore`) |
| `servicio/config.py` | lee la configuración desde el entorno **al usarla, nunca al importar**, y no revela la clave |
| `.env.example` | los nombres de las variables, sin valores secretos (el `.env` real no se sube) |
| `buscar_secretos.py` | 5 comprobaciones: ningún secreto en archivos, `.env` ignorado y no versionado, plantilla limpia, imágenes sin valores |
| `verificar_stack.py` | levanta la composición en modo simulado, pasa 7 comprobaciones y siempre la apaga |
| `verificar_entrega.py` | 7 comprobaciones sobre la entrega completa (composición, README, variables, puertos y registro de revisión) |
| `docs/verificacion_cruzada.md` | el registro de la revisión de un par, con los hallazgos y la decisión del autor |

**Regla:** la imagen se construye **sin secretos** y se arranca **con ellos**. Una clave puesta con `COPY`, `ENV` o `ARG` queda legible en la imagen y su historial; por eso la clave entra solo como variable de entorno al crear el contenedor.

**Para el servidor** (`portal.arquitectochile.com` y similares) falta aún un control de acceso y límites de uso a la API, antes de exponerla fuera de `127.0.0.1`: hoy cualquiera que la alcance podría gastar la cuota de Gemini.

## Reglas del programa

Ningún secreto va en el código ni en el repositorio; cada proyecto tiene su propio entorno virtual; todo el trabajo vive en GitHub.
