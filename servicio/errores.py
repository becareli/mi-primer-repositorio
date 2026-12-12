"""UN SOLO FORMATO DE ERROR para todo el servicio (Bloque 36).

Idea de obra: es el formulario único de "no conformidad". Sea cual sea el problema
(dato inválido, borrador inexistente, método equivocado, falla interna), quien llama
recibe siempre {"codigo", "mensaje" y, si aplica, "campos"}: un código que un programa
puede comparar y un mensaje que una persona puede leer.

Regla de privacidad: el error NUNCA repite el valor recibido (podría traer un correo o
el texto de una consulta) ni el texto de una excepción interna (podría traer rutas o claves).
"""
import logging

from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from servicio.contratos import ContratoIncumplido
from servicio.respaldo import ModeloNoDisponible
from servicio.logica import BorradorInexistente, ServicioNoDisponible

logger = logging.getLogger("servicio")

CODIGOS = {404: "no_encontrado", 405: "metodo_no_permitido"}


def error(estado, codigo, mensaje, **extra):
    """El molde común: arma la respuesta JSON con estado, código y mensaje."""
    return JSONResponse(status_code=estado, content={"codigo": codigo, "mensaje": mensaje, **extra})


async def entrada_invalida(request, exc):
    """422: dice QUÉ campo falla y por qué, sin copiar el valor recibido."""
    campos = []
    for e in exc.errors():
        partes = [p for p in e["loc"][1:] if isinstance(p, str)]  # sin las posiciones numéricas
        campos.append({"campo": ".".join(partes) or "cuerpo", "problema": e["msg"]})
    return error(422, "entrada_invalida", "La peticion no cumple el formato esperado.", campos=campos)


async def error_http(request, exc):
    """404 (ruta inexistente) y 405 (método no permitido) que lanza el propio framework."""
    codigo = CODIGOS.get(exc.status_code, f"http_{exc.status_code}")
    return error(exc.status_code, codigo, str(exc.detail))


async def borrador_inexistente(request, exc):
    """404: el trace_id tiene formato correcto pero no hay un borrador pendiente con ese folio."""
    return error(404, "no_encontrado", f"No hay un borrador pendiente con trace_id {exc}.")


async def servicio_no_disponible(request, exc):
    """503: no es culpa de quien llama; el modelo o el índice no respondieron (clave, red, cuota)."""
    return error(503, "servicio_no_disponible", f"El servicio no pudo responder ahora: {exc}")


async def modelo_no_disponible(request, exc):
    """503: se pidio el modelo real, no esta disponible y nadie permitio el respaldo. Falla a la vista."""
    return error(503, "modelo_no_disponible", f"El modelo no esta disponible: {exc}.")


async def error_interno(request, exc):
    """500: una falla que nadie previó. Al cliente, lo mínimo; al registro, método, ruta y tipo."""
    if isinstance(exc, ContratoIncumplido):  # su mensaje es seguro: nombra el componente, nunca el valor
        logger.error("contrato incumplido en %s %s: %s", request.method, request.url.path, exc)
    else:
        logger.error("error interno en %s %s: %s", request.method, request.url.path, type(exc).__name__)
    return error(500, "error_interno", "Ocurrio un error inesperado.")


def registrar(app):
    app.add_exception_handler(RequestValidationError, entrada_invalida)
    app.add_exception_handler(StarletteHTTPException, error_http)
    app.add_exception_handler(BorradorInexistente, borrador_inexistente)
    app.add_exception_handler(ServicioNoDisponible, servicio_no_disponible)
    app.add_exception_handler(ModeloNoDisponible, modelo_no_disponible)
    app.add_exception_handler(Exception, error_interno)
