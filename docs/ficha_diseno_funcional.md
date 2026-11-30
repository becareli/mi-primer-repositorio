# Ficha de Diseño Funcional

Copiloto de pre-revisión de ArquitectoChile.com · Patricio Becar Elissegaray, Arquitecto Revisor Independiente (Registro MINVU Rol 237-13)

## 1. Problema de negocio

Propietarios, mandantes y arquitectos que tramitan un permiso de edificación en Chile no saben si su proyecto es un edificio de uso público ni si necesitan el informe favorable de un Revisor Independiente, y muchas veces lo descubren tarde, con el expediente ya observado por la Dirección de Obras. Hoy ArquitectoChile.com responde cada consulta a mano, revisando la LGUC, la OGUC y las circulares DDU: unas 10 consultas al mes (estimación) de unos 30 minutos cada una, es decir, 5 horas mensuales del arquitecto revisor (estimación), y la mayoría de quienes preguntan no se convierte en cliente porque no recibe una respuesta rápida y respaldada. Se espera que cada consulta reciba en minutos una precalificación con la norma citada, revisada por el arquitecto antes de enviarse, para que quien califica pida su presupuesto en el mismo paso.

## 2. Requerimientos y alcance (MVP)

### Requerimientos funcionales

- RF-01: El usuario envía una pregunta a un endpoint de consulta y recibe en JSON un borrador de respuesta, su trace_id y la lista de fuentes citadas.
- RF-02: Cada respuesta cita al menos una norma del corpus con su estado de verificación; si no hay cita válida o el contexto no es confiable, la consulta se deriva al arquitecto en vez de responder.
- RF-03: El usuario envía los destinos y superficies de su proyecto y recibe la carga de ocupación, si es edificio de uso público y si el informe favorable es obligatorio, calculados en Python con la tabla de la OGUC.
- RF-04: El arquitecto aprueba o rechaza cada borrador mediante un endpoint; solo un borrador aprobado queda listo para enviar al cliente.
- RF-05: El servicio completo se levanta con un solo comando dentro de un contenedor.
- RF-06: El usuario deja una solicitud de presupuesto (datos simulados del proyecto y de contacto) que queda unida a su precalificación.
- RF-07: A partir de un mensaje libre del usuario, el servicio extrae la ficha del proyecto (rol del cliente, destino, comuna, superficies, estructura).
- RF-08: El servicio revisa automáticamente los planos y el expediente completo en PDF.
- RF-09: El servicio envía por correo la respuesta aprobada al cliente real.
- RF-10: El servicio funciona integrado en producción en el sitio arquitectochile.com.

### Requerimientos no funcionales

- RNF-01: El endpoint de consulta responde en menos de 20 segundos en al menos 9 de cada 10 consultas de prueba (hoy la generación tarda unos 15,5 s).
- RNF-02: En los registros de 10 consultas de prueba que incluyen un correo ficticio, 0 líneas contienen el texto completo de la pregunta o el correo; solo largos, huellas y conteos.
- RNF-03: Con k=3, el recall@3 es de al menos 0,90 sobre las 19 preguntas etiquetadas del conjunto de evaluación (hoy 0,972).
- RNF-04: El costo promedio es menor a USD 0,01 por consulta en 10 consultas de prueba (hoy USD 0,0065, tarifa vigente hasta el 31-12-2026).
- RNF-05: La calculadora de carga coincide con el cálculo manual en 10 de 10 casos de prueba con destinos de la OGUC 4.2.4.
- RNF-06: El servicio levanta desde cero en un contenedor, siguiendo el README, en menos de 10 minutos.

### Alcance

Imprescindible: RF-01, RF-02, RF-03, RF-04, RF-05
Deseable: RF-06, RF-07
Fuera de alcance: RF-08 (requiere expedientes reales de clientes y lectura de planos, inabordable en el tiempo del programa), RF-09 (requiere enviar correos a clientes reales), RF-10 (requiere el sitio en producción; no hay frontend en el programa)

Comprobado con `python presupuesto\presupuesto_alcance.py`: con 40 horas disponibles (estimación), el MVP usa 19,5 de 20,0 horas netas, incluye los 5 imprescindibles y cubre las tres capas obligatorias (api, rag y contenedor).

## 3. Arquitectura de la solución

Diagrama: docs/diagrama_arquitectura.png

- Modelo: Gemini (gemini-3.8-flash) mediante API, con la clave GEMINI_API_KEY en el Archivo .env, que entra al arrancar y no vive en la imagen.
- Vector store: Chroma persistido en la carpeta vectorstore/, alimentado desde corpus/ con actualización incremental por huella.
- Orquestación: servicio_rag.py coordina recuperación, filtro de inyección y generación con citas; la aprobación humana usa LangGraph con interrupt(), y la Calculadora de carga en Python decide si es edificio de uso público.
- Exposición: Servicio FastAPI con los endpoints POST /consultas y POST /aprobaciones.
- Empaquetado: Contenedor Docker con vectorstore/ montado como volumen.

## 4. Criterios de aceptación

[PENDIENTE: se completa en el Bloque 34]

## 5. Plan de construcción por hitos

[PENDIENTE: se completa en el Bloque 34]
