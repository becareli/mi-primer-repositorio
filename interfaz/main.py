"""PANEL DE PRUEBAS del copiloto de ArquitectoChile: el segundo servicio de la composicion (Bloque 38).

Idea de obra: la API es la oficina tecnica; esta interfaz es la ventanilla de atencion con dos
formularios. NO es la web publica de arquitectochile.com: es un panel para probar el copiloto.

Decision de diseno: la interfaz solo expone dos de los tres endpoints de la API
(consultas y precalificaciones). El endpoint de APROBACIONES, que es la decision del arquitecto,
no tiene puerta aqui: quien consulta nunca puede aprobarse a si mismo.

La direccion de la API llega por la variable API_URL. Dentro de la red de Docker Compose el
servicio se llama por su NOMBRE ("api"), nunca por "localhost": dentro de un contenedor,
localhost es el propio contenedor.
"""
import json
import os
import urllib.error
import urllib.request

from fastapi import FastAPI
from fastapi.responses import HTMLResponse, JSONResponse

API_URL = os.environ.get("API_URL", "http://api:8000")
# El modelo real tarda ~15 s en responder; el modo simulado, milisegundos.
TIMEOUT = float(os.environ.get("API_TIMEOUT", "30"))

app = FastAPI(title="Panel de pruebas del copiloto de ArquitectoChile")

PAGINA = """<!doctype html>
<html lang="es"><head><meta charset="utf-8">
<title>Copiloto ArquitectoChile - panel de pruebas</title>
<style>
 body{font-family:system-ui,sans-serif;max-width:760px;margin:2rem auto;padding:0 1rem;color:#222}
 h1{font-size:1.4rem} h2{font-size:1.1rem;margin-top:2rem}
 label{display:block;margin:.6rem 0 .2rem} select,input,textarea{width:100%;padding:.4rem;box-sizing:border-box}
 button{margin-top:.8rem;padding:.5rem 1rem} pre{background:#f4f4f4;padding:.8rem;white-space:pre-wrap}
 .aviso{font-size:.85rem;color:#555}
</style></head><body>
<h1>Copiloto de pre-revision - panel de pruebas</h1>
<p class="aviso">Resultados preliminares, sujetos a revision del arquitecto. La aprobacion de cualquier
respuesta la decide el arquitecto en la API; este panel no puede aprobar nada.</p>

<h2>1. El proyecto requiere informe favorable?</h2>
<label for="destino">Destino</label>
<select id="destino">
 <option value="oficinas">Oficinas</option>
 <option value="vivienda_hasta_60">Vivienda (unidades hasta 60 m2)</option>
 <option value="educacion_salas_de_clase">Educacion: salas de clase</option>
 <option value="salud_ambulatorio_y_diagnostico">Salud: ambulatorio y diagnostico</option>
 <option value="comercio_sala_venta_niveles_menos1_1_y_2">Comercio: sala de venta (niveles -1, 1 y 2)</option>
 <option value="hogares_de_ninos">Hogares de ninos</option>
 <option value="restaurantes_comedores_salones_de_juego">Restaurantes y salones</option>
</select>
<label for="m2">Superficie (m2)</label>
<input id="m2" type="number" min="1" step="any" value="1500">
<button onclick="calcular()">Calcular</button>
<pre id="r1"></pre>

<h2>2. Consulta sobre la norma</h2>
<label for="q">Pregunta</label>
<textarea id="q" rows="3">Que es un edificio de uso publico?</textarea>
<button onclick="preguntar()">Preguntar</button>
<pre id="r2"></pre>

<script>
async function mostrar(url, destino){
  const r = await fetch(url);
  const t = await r.json();
  document.getElementById(destino).textContent = "HTTP " + r.status + "\\n" + JSON.stringify(t, null, 2);
}
function calcular(){
  const d = encodeURIComponent(document.getElementById("destino").value);
  const m = encodeURIComponent(document.getElementById("m2").value);
  mostrar("/calcular?destino=" + d + "&superficie_m2=" + m, "r1");
}
function preguntar(){
  mostrar("/preguntar?texto=" + encodeURIComponent(document.getElementById("q").value), "r2");
}
</script></body></html>"""


def llamar_api(ruta, cuerpo):
    """POST a la API. Devuelve (estado_http, datos). Reenvia tal cual los errores de la API."""
    datos = json.dumps(cuerpo).encode("utf-8")
    peticion = urllib.request.Request(
        API_URL + ruta, data=datos, headers={"Content-Type": "application/json"}, method="POST"
    )
    try:
        with urllib.request.urlopen(peticion, timeout=TIMEOUT) as r:
            return r.status, json.loads(r.read())
    except urllib.error.HTTPError as e:  # la API respondio con un error (422, 503...): se transmite
        return e.code, json.loads(e.read())
    except (urllib.error.URLError, OSError):  # la API no esta: error previsto, no un fallo de la interfaz
        return 502, {"codigo": "api_no_disponible", "mensaje": "No se pudo contactar a la API."}


@app.get("/", response_class=HTMLResponse, include_in_schema=False)
def inicio():
    return PAGINA


@app.get("/salud")
def salud():
    return {"estado": "ok", "api": API_URL}


@app.get("/preguntar")
def preguntar(texto: str):
    estado, datos = llamar_api("/consultas", {"pregunta": texto})
    return JSONResponse(datos, status_code=estado)


@app.get("/calcular")
def calcular(destino: str, superficie_m2: float):
    estado, datos = llamar_api(
        "/precalificaciones", {"sectores": [{"destino": destino, "superficie_m2": superficie_m2}]}
    )
    return JSONResponse(datos, status_code=estado)
