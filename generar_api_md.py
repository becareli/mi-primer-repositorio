"""Genera docs/api.md ejecutando cada ejemplo contra la aplicacion.

Uso:
    python generar_api_md.py               # escribe docs/api.md
    python generar_api_md.py --comprobar   # falla si no esta al dia

Se ejecuta desde la raiz del repositorio. No necesita Docker ni clave: usa el modelo simulado, y los
registros y la bandeja de salida van a una carpeta temporal.
"""
import contextlib
import json
import os
import sys
import tempfile
from pathlib import Path

from fastapi.testclient import TestClient

from ejemplos_api import EJEMPLOS, SALUD_CAMPOS
from servicio import config, logica
from servicio.main import app
from carga_ocupacion import TABLA_M2_POR_PERSONA

SALIDA = Path("docs/api.md")
BASE = "http://127.0.0.1:8000"
CORRECTA = "Respuesta correcta."
FOLIO = "trace-1a2b3c4d"  # el folio real cambia en cada ejecucion; en el documento se muestra este

# Entorno con que se ejecutan los ejemplos, para que el documento salga igual en cualquier equipo.
ENTORNO_BASE = {"SERVICIO_SIMULADO": "1", "MODELO": "simulado", "PERMITIR_RESPALDO": "0",
                "ENTORNO": "desarrollo", "GEMINI_API_KEY": None}


def regla(esquema):
    """Resume las restricciones de un campo en una frase corta."""
    partes = []
    if "minLength" in esquema and "maxLength" in esquema:
        partes.append(f"{esquema['minLength']} a {esquema['maxLength']} caracteres")
    if "pattern" in esquema:
        partes.append(f"formato `{esquema['pattern']}`")
    if "exclusiveMinimum" in esquema:
        partes.append(f"mayor que {esquema['exclusiveMinimum']}")
    if "minItems" in esquema:
        partes.append(f"al menos {esquema['minItems']} elemento")
    if "enum" in esquema:
        if len(esquema["enum"]) <= 4:
            partes.append("uno de: " + ", ".join(f"`{v}`" for v in esquema["enum"]))
        else:
            partes.append(f"uno de {len(esquema['enum'])} valores (ver la tabla de destinos)")
    return ", ".join(partes) or "sin restricción"


def esquema_de(spec, ref):
    return spec["components"]["schemas"][ref.rsplit("/", 1)[1]]


def campos_de(spec, esquema, prefijo=""):
    """Aplana los campos de un esquema, entrando en las listas de objetos (sectores[].destino)."""
    filas = []
    for nombre, e in esquema.get("properties", {}).items():
        e_resuelto = e
        if "$ref" in e:
            e_resuelto = {**esquema_de(spec, e["$ref"]), **{k: v for k, v in e.items() if k != "$ref"}}
        filas.append((prefijo + nombre, e_resuelto))
        item = e.get("items", {})
        if "$ref" in item:
            filas += campos_de(spec, esquema_de(spec, item["$ref"]), prefijo + nombre + "[].")
    return filas


def curl(ej, cuerpo=None):
    if cuerpo is None:
        return f"curl -s {BASE}{ej['ruta']}"
    texto = json.dumps(cuerpo, ensure_ascii=False)
    return f"curl -s -X {ej['metodo']} {BASE}{ej['ruta']} -H \"Content-Type: application/json\" -d '{texto}'"


def python_de(ej, cuerpo=None):
    """El mismo ejemplo como una linea de Python, que funciona igual en PowerShell, CMD y Linux."""
    url = f"{BASE}{ej['ruta']}"
    if cuerpo is not None:
        llamada = f"httpx2.post('{url}', json={cuerpo!r})"
    else:
        llamada = f"httpx2.get('{url}')"
    return f'python -c "import httpx2; r = {llamada}; print(r.status_code, r.json())"'


def condicion(ej):
    """Frase que dice con que variables se obtiene el ejemplo."""
    partes = [f"sin `{m}`" if v is None else f"con `{m}={v}`" for m, v in ej.get("entorno", {}).items()]
    if not partes:
        return None
    return f"Se obtiene arrancando el servicio {' y '.join(partes)}."


@contextlib.contextmanager
def con_entorno(entorno):
    """Fija variables de entorno y las restaura al salir."""
    antes = {n: os.environ.get(n) for n in entorno}
    for nombre, valor in entorno.items():
        if valor is None:
            os.environ.pop(nombre, None)
        else:
            os.environ[nombre] = valor
    try:
        yield
    finally:
        for nombre, valor in antes.items():
            if valor is None:
                os.environ.pop(nombre, None)
            else:
                os.environ[nombre] = valor


@contextlib.contextmanager
def aislado():
    """Ejecuta los ejemplos sin tocar tu .env, tus registros ni tu bandeja de salida."""
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        carpeta = str(Path(tmp) / "bandeja_salida")
        bandeja_antes, cargado_antes = logica.rag.CARPETA_BANDEJA, config._cargado
        logs_listos_antes = logica._logs_listos
        logica.rag.CARPETA_BANDEJA = carpeta
        config._cargado = True  # no leer .env: la clave de quien genera no debe cambiar el documento
        if not logs_listos_antes:
            logica.rag.configurar_logs(str(Path(tmp) / "logs"))
            logica.rag.logger.handlers = [h for h in logica.rag.logger.handlers
                                          if h.__class__.__name__ == "FileHandler"]
            logica._logs_listos = True
        try:
            yield carpeta
        finally:
            logica.rag.CARPETA_BANDEJA, config._cargado = bandeja_antes, cargado_antes
            if not logs_listos_antes:
                for h in list(logica.rag.logger.handlers):
                    h.close()
                    logica.rag.logger.removeHandler(h)
                logica._logs_listos = False


def ocultar_carpeta(texto, carpeta):
    """Cambia la carpeta temporal por "bandeja_salida". En Windows la ruta lleva barras invertidas y el JSON
    las escribe dobles, asi que se reemplazan las dos formas."""
    escapada = json.dumps(carpeta)[1:-1]
    return texto.replace(escapada, "bandeja_salida").replace(carpeta, "bandeja_salida")


def ejecutar(cliente, ej, folios, carpeta):
    """Ejecuta un ejemplo. Devuelve (estado, cuerpo, cuerpo_de_la_peticion con el folio de muestra)."""
    cuerpo = dict(ej["json"]) if "json" in ej else None
    if "folio_de" in ej:
        cuerpo["trace_id"] = folios[ej["folio_de"]]
    entorno = {**ENTORNO_BASE, **ej.get("entorno", {})}
    with con_entorno(entorno):
        r = cliente.request(ej["metodo"], ej["ruta"], json=cuerpo)
    texto = json.dumps(r.json(), ensure_ascii=False, indent=2)
    if r.status_code == 200 and "trace_id" in r.json() and ej["ruta"] == "/consultas":
        folios[ej["id"]] = r.json()["trace_id"]
    for ej_id, folio in folios.items():
        texto = texto.replace(folio, FOLIO)
    texto = ocultar_carpeta(texto, carpeta)
    if cuerpo is not None and "folio_de" in ej:
        cuerpo["trace_id"] = FOLIO
    return r.status_code, texto, cuerpo


def seccion_ejemplo(cliente, ej, folios, carpeta):
    estado, texto, cuerpo = ejecutar(cliente, ej, folios, carpeta)
    lineas = [f"#### {ej['id']}. {ej['titulo']}", ""]
    nota = condicion(ej)
    if nota:
        lineas += [nota, ""]
    lineas += ["```", curl(ej, cuerpo), "```", "",
               "En Windows PowerShell, o si prefieres Python (`httpx2` se instala con `pip install -r requirements.txt`):", "",
               "```", python_de(ej, cuerpo), "```", "",
               f"Respuesta: estado **{estado}**.", "", "```json", texto, "```", ""]
    return lineas


def datos_extra(ruta):
    """Tablas que el contrato no tiene y quien usa la API necesita."""
    if ruta == "/salud":
        lineas = ["**Campos de la respuesta**", "", "| Campo | Significado |", "|---|---|"]
        lineas += [f"| `{n}` | {t} |" for n, t in SALUD_CAMPOS.items()]
        return lineas + [""]
    if ruta == "/precalificaciones":
        lineas = ["**Destinos que acepta (tabla del Art. 4.2.4 de la OGUC)**", "",
                  "| Destino | m² por persona |", "|---|---|"]
        lineas += [f"| `{d}` | {m} |" for d, m in TABLA_M2_POR_PERSONA.items()]
        return lineas + ["", "Un proyecto es edificio de uso público si su carga total supera 100 personas "
                         "(exactamente 100 no lo es).", ""]
    if ruta == "/aprobaciones":
        return ["El `trace_id` es el folio que devuelve `POST /consultas` en un borrador pendiente. "
                "Cada borrador se resuelve una sola vez: aprobarlo deja el archivo en `bandeja_salida/`, "
                "rechazarlo no envía nada.", ""]
    return []


def seccion_operacion(cliente, spec, metodo, ruta, op, folios, carpeta):
    lineas = [f"### {metodo.upper()} {ruta}", "", op["summary"] + ".", ""]
    if op.get("description"):
        lineas += [" ".join(op["description"].split()), ""]
    if "requestBody" in op:
        ref = op["requestBody"]["content"]["application/json"]["schema"]["$ref"]
        lineas += ["**Cuerpo (JSON)**", "", "| Campo | Regla | Descripción |", "|---|---|---|"]
        for nombre, e in campos_de(spec, esquema_de(spec, ref)):
            if e.get("type") == "object" or e.get("properties"):
                continue
            lineas.append(f"| `{nombre}` | {regla(e)} | {e.get('description', '')} |")
        lineas.append("")
    lineas += datos_extra(ruta)
    lineas += ["**Respuestas**", "", "| Estado | Significado |", "|---|---|"]
    for codigo, r in op["responses"].items():
        texto = CORRECTA if codigo == "200" else r["description"]
        lineas.append(f"| {codigo} | {texto} |")
    lineas += ["", "**Ejemplos**", ""]
    for e in EJEMPLOS:
        if e["metodo"] == metodo.upper() and e["ruta"] == ruta:
            lineas += seccion_ejemplo(cliente, e, folios, carpeta)
    return lineas


def seccion_errores(spec):
    esquema = esquema_de(spec, "#/components/schemas/ErrorRespuesta")
    lineas = ["## Formato de los errores", "", "Todos los errores tienen la misma forma:", "",
              "| Campo | Descripción |", "|---|---|"]
    for nombre, e in esquema["properties"].items():
        descripcion = e.get("description", "")
        lineas.append(f"| `{nombre}` | {descripcion} |")
    lineas += ["", "Dos errores los lanza el propio framework y siguen la misma forma: una ruta que no existe responde 404 "
               "con `no_encontrado`, y un método que la ruta no admite (por ejemplo GET en `/consultas`) responde 405 con "
               "`metodo_no_permitido`. Su `mensaje` viene en inglés."]
    return lineas + [""]


def sin_ejemplos(spec):
    """Operaciones del servicio que ningun ejemplo ilustra."""
    cubiertas = {(e["metodo"], e["ruta"]) for e in EJEMPLOS}
    return [f"{metodo.upper()} {ruta}"
            for ruta, metodos in spec["paths"].items()
            for metodo in metodos if (metodo.upper(), ruta) not in cubiertas]


def documento():
    cliente = TestClient(app, raise_server_exceptions=False)
    spec = app.openapi()
    lineas = ["# Referencia de la API", "",
              "Generado por `generar_api_md.py`: cada respuesta es la que el servicio devuelve. "
              "No se edita a mano.", "", f"Dirección base: `{BASE}`", ""]
    folios = {}
    with aislado() as carpeta:
        for ruta, metodos in spec["paths"].items():
            for metodo, op in metodos.items():
                lineas += seccion_operacion(cliente, spec, metodo, ruta, op, folios, carpeta)
    lineas += seccion_errores(spec)
    return "\n".join(lineas)


def main(argumentos):
    faltan = sin_ejemplos(app.openapi())
    if faltan:
        print("sin ejemplos: " + ", ".join(faltan))
        return 1
    texto = documento()
    if "--comprobar" in argumentos:
        actual = SALIDA.read_text(encoding="utf-8") if SALIDA.exists() else ""
        if actual != texto:
            print(f"{SALIDA} esta desactualizado: ejecuta python generar_api_md.py")
            return 1
        print(f"{SALIDA} esta al dia con el servicio")
        return 0
    SALIDA.parent.mkdir(exist_ok=True)
    SALIDA.write_text(texto, encoding="utf-8")
    print(f"escrito {SALIDA}: {len(EJEMPLOS)} ejemplos ejecutados")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
