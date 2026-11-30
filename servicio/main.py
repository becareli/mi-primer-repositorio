"""LA VENTANILLA HTTP: un endpoint por funcionalidad, sin lógica de negocio.

Arranque (siempre desde la raíz del repositorio):
    uvicorn servicio.main:app --reload
Documentación: http://127.0.0.1:8000/docs
"""
from fastapi import FastAPI
from fastapi.responses import JSONResponse

from servicio import logica
from servicio.esquemas import (
    Borrador, Consulta, Decision, Precalificacion, ResultadoDecision, ResultadoPrecalificacion,
)

app = FastAPI(
    title="Copiloto de pre-revisión de ArquitectoChile",
    version="0.1.0",
    description=(
        "Responde consultas sobre edificios de uso público e informe favorable del Revisor "
        "Independiente, con la norma citada. Nada llega al cliente sin la aprobación del arquitecto."
    ),
)


@app.exception_handler(logica.ServicioNoDisponible)
def _servicio_no_disponible(request, error):
    return JSONResponse(status_code=503, content={"detail": f"El servicio no pudo responder ahora: {error}"})


@app.exception_handler(logica.BorradorInexistente)
def _borrador_inexistente(request, error):
    return JSONResponse(status_code=404, content={"detail": f"No hay un borrador pendiente con trace_id {error}."})


@app.get("/salud", tags=["sistema"], summary="Comprobar el servicio")
def salud():
    return {"estado": "ok"}


@app.post("/consultas", response_model=Borrador, tags=["consultas"], summary="Consultar la norma")
def consultar(consulta: Consulta):
    """Devuelve un borrador con la norma citada y su estado de verificación.

    Si no hay cita válida o el contexto no es confiable, la consulta se deriva al
    arquitecto y no se genera borrador.
    """
    return logica.responder(consulta.pregunta)


@app.post("/precalificaciones", response_model=ResultadoPrecalificacion, tags=["precalificaciones"],
          summary="Calcular carga de ocupación y uso público")
def precalificar(precalificacion: Precalificacion):
    """Calcula en Python, con la tabla del Art. 4.2.4 de la OGUC, la carga de ocupación,
    si el proyecto es edificio de uso público y si el informe favorable es obligatorio."""
    return logica.precalificar(precalificacion.sectores)


@app.post("/aprobaciones", response_model=ResultadoDecision, tags=["aprobaciones"],
          summary="Aprobar o rechazar un borrador")
def decidir(decision: Decision):
    """Registra la decisión del arquitecto sobre un borrador pendiente. Solo un borrador
    aprobado queda en bandeja_salida/ listo para enviar al cliente."""
    return logica.decidir(decision.trace_id, decision.decision)
