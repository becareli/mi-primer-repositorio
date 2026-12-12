# Diario de fricción: revisión en frío del README anterior

Proyecto revisado: el copiloto de ArquitectoChile, leyendo el README que había antes del Bloque 44 como lo haría
una persona que llega al repositorio sin conocerlo. Cada fila es un momento en que esa persona se detendría o
tendría que adivinar. La última columna dice qué sección del README lo habría evitado.

| Nº | Qué pasó | Qué faltaba | Sección |
|---|---|---|---|
| 1 | La carpeta raíz tiene unas 60 entradas, entre verificadores y scripts de cada bloque, y ninguna guía de cuál importa. | Qué hay en cada carpeta y qué archivos son el servicio. | Estructura |
| 2 | Los Requisitos solo piden Docker; Python 3.12 aparece como opcional, sin decir para qué. | Qué hay que tener antes de empezar y para qué sirve cada cosa. | Requisitos |
| 3 | Los pasos de instalación del entorno de desarrollo estaban al final, en la sección 1 de la parte numerada, después de cinco secciones de Docker. | Los pasos de instalación, a la vista y en orden. | Instalación |
| 4 | Hay requirements.txt y requirements-dev.txt y el camino rápido no dice cuál instalar ni para qué. | Qué archivo instalar y por qué. | Instalación |
| 5 | Sin Docker no hay comando para arrancar el servicio; solo se ve en la última línea del Dockerfile. | El comando para arrancar sin contenedor. | Cómo arrancar |
| 6 | La tabla de variables no trae MODELO ni PERMITIR_RESPALDO, que sí están en .env.example y en el código. | Cada variable, si es secreto y su valor por omisión. | Configuración |
| 7 | /salud dice "simulado" y el borrador es un marcador fijo; la explicación está en un paso de la comprobación, no donde se busca. | Qué debe verse cuando todo va bien y qué es normal en modo simulado. | Cómo comprobar |
| 8 | Para saber qué enviar a /consultas hay que ir a la sección 11, lejos del inicio. | Las operaciones del servicio y el cuerpo de cada una. | Descripción |
| 9 | El folio de un borrador tiene la forma trace-1a2b3c4d y POST /aprobaciones lo exige; el formato solo aparece en el mensaje de error. | El formato del identificador. | Descripción |
| 10 | Las limitaciones de seguridad (A-07, H-04, H-05) están dentro de la sección de riesgos y no junto a las demás limitaciones. | Lo que se sabe que no hace bien el copiloto, en un solo lugar. | Limitaciones |
| 11 | No hay explicación de por qué las cuentas viven en Python, por qué el arquitecto aprueba cada borrador ni por qué el modo por omisión es simulado. | El porqué de cada decisión, con lo que cuesta. | Decisiones |
| 12 | Con Docker levantado el puerto 8000 está ocupado y no se puede probar sin contenedor; nada lo avisa. | Qué hacer cuando el puerto está ocupado. | Problemas frecuentes |
