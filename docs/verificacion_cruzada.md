# Verificación cruzada del despliegue

Revisor: Patricio Becar (autorrevisión)
Repositorio revisado: copiloto-arquitectochile (rama main)
Fecha: 2026-12-06
Se siguió únicamente: README.md

## Resultado por criterio

- VC-1 (clon limpio): PASA - `git clone https://github.com/becareli/mi-primer-repositorio.git revision-limpia` en una carpeta nueva; quedó el commit 031e4e4 (compone la API y la interfaz con Docker Compose).
- VC-2 (configuración documentada): PASA - `copy .env.example .env` copió la plantilla; la tabla del README explica GEMINI_API_KEY, SERVICIO_SIMULADO y ENTORNO, y aclara que la clave puede quedar vacía.
- VC-3 (arranque con un comando): PASA - tras `docker compose down --rmi all`, `docker compose up -d --build` reconstruyó las dos imágenes desde cero y terminó con código de salida 0 (api Healthy, interfaz Started).
- VC-4 (servicios sanos y alcanzables): PASA - a los 25 s `docker compose ps` mostró api e interfaz en healthy; http://127.0.0.1:8000/salud respondió {"estado":"ok","entorno":"desarrollo","modelo":"simulado"} y el panel en http://127.0.0.1:8080 respondió HTTP 200. Observación en el Hallazgo 1.
- VC-5 (comportamiento verificable): PASA - en el panel, Oficinas 1500 m2 con Calcular dio HTTP 200 con carga_total 150, uso_publico true e informe_obligatorio true; Preguntar dio HTTP 200 con estado borrador_pendiente, la fuente "LGUC art. 116 bis; Circular DDU 514" (VERIFICADO) y el aviso de que el arquitecto debe aprobarlo en POST /aprobaciones.
- VC-6 (sin secretos y apagado limpio): PASA - `docker compose down` eliminó los dos contenedores y la red, y `docker compose ps` quedó vacío; `python buscar_secretos.py copiloto-arquitectochile/api:0.2 copiloto-arquitectochile/interfaz:0.1` dio 5 de 5.

## Hallazgos

- Hallazgo 1 (VC-4): el README dice que `docker compose ps` debe mostrar `healthy`, pero justo después del `up` la interfaz figuró como `health: starting` durante unos segundos (estuvo sana a los 24 s). Quien siga el texto al pie de la letra podría creer que falló.
  Decisión: aceptado - se agregó al README la indicación de esperar hasta 30 segundos y repetir el comando; el cambio es solo de texto y no se repitió el clon limpio.
- Hallazgo 2 (VC-5): al pulsar Preguntar con "Quisiera saber si un gimnasio es un edificio de uso público o no.", el texto del borrador ("Respuesta simulada: según el documento [1], este es el criterio aplicable.") no responde nada y no se entiende. El README no avisa de que en modo simulado ese texto es un marcador fijo.
  Decisión: aceptado - se agregó al paso 4 del README que, en modo simulado, el borrador es un marcador fijo que sirve para comprobar el recorrido, y que la respuesta real exige SERVICIO_SIMULADO=0 y una GEMINI_API_KEY propia.

## Nota de método

Esta es una autorrevisión diferida: se hizo más de dos días después del último cambio de código (3 de diciembre, 13:42; revisión el 5 al 6 de diciembre), en una terminal nueva sin el entorno virtual y en un clon limpio. No reemplaza la mirada de otra persona y se avisa así a quien evalúa la actividad. Los comandos de Docker se ejecutaron con archivos auxiliares de apoyo, que repiten los comandos del README y guardan su salida; no forman parte del repositorio. Las pruebas 2 a 4 de la sección "Cómo comprobar que funciona" se hicieron a mano en el navegador.
