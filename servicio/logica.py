"""TU FUNCIONALIDAD: el trabajo real del copiloto, sin nada de HTTP.

Idea de obra: main.py es la ventanilla; aquí está la oficina técnica. Cada función
usa lo que ya construiste en el Módulo 2 (servicio_rag.py y carga_ocupacion.py).

Regla del Bloque 35: NADA se construye ni se conecta al importar este archivo.
El índice, el modelo y el grafo de aprobación se crean la primera vez que se usan,
así el servicio arranca (y muestra /docs) aunque no haya clave de Gemini.
"""
import os
import uuid

from langgraph.types import Command

from servicio import cadena, config, respaldo, seguridad
import indexar_corpus as ic
import servicio_rag as rag
from carga_ocupacion import DESTINOS_RESIDENCIALES, calcular_carga, es_edificio_uso_publico
from logging_rag import huella

ADVERTENCIA_EQUIPAMIENTO = (
    "Resultado orientativo: un edificio de uso público es un edificio destinado a equipamiento "
    "con carga mayor a 100 personas. El arquitecto confirma el destino antes de comunicarlo."
)

_logs_listos = False
_grafo = None
_pendientes = set()  # trace_id de borradores que esperan la decisión del arquitecto
_estado_por_norma = None


class ServicioNoDisponible(Exception):
    """El modelo o el índice no pudieron responder ahora (falta la clave, red, cuota)."""


class BorradorInexistente(Exception):
    """No hay un borrador pendiente con ese trace_id."""


def _simulado():
    """Con el simulado o con el respaldo se usan embeddings simulados: sin clave y sin costo.

    Si el modelo pedido no esta disponible y nadie permitio el respaldo, falla a la vista (503)."""
    return respaldo.elegir_modelo().nombre != "real"


def _preparar():
    """Se ejecuta en la primera consulta: carga .env, abre los logs y arma el grafo."""
    global _logs_listos, _grafo
    if not _logs_listos:
        config.cargar_entorno()
        rag.configurar_logs()
        _logs_listos = True
    if _grafo is None:
        _grafo = rag.construir_grafo_envio()
    if not _simulado():
        try:
            config.clave_modelo()  # solo comprueba que exista; el valor no se guarda ni se imprime
        except config.ConfiguracionIncompleta as error:
            raise ServicioNoDisponible(str(error)) from error


def _estado_de(norma):
    global _estado_por_norma
    if _estado_por_norma is None:
        _estado_por_norma = {d.metadata["fuente"]: d.metadata["estado"] for d in ic.construir_documentos()}
    return _estado_por_norma.get(norma, "sin estado")


def _derivado(trace_id, mensaje):
    return {"estado": "derivado_al_arquitecto", "borrador": "", "trace_id": trace_id,
            "fuentes": [], "mensaje": mensaje}


def responder(pregunta):
    """RF-01 y RF-02: borrador con norma citada, o derivación al arquitecto."""
    _preparar()
    regla = seguridad.detectar_inyeccion(pregunta)
    if regla:  # la pregunta intenta dar órdenes: no se llama al modelo
        trace_id = "trace-" + uuid.uuid4().hex[:8]
        token = rag.trace_id_var.set(trace_id)
        try:
            rag.evento("pregunta_sospechosa", pregunta_len=len(pregunta), pregunta_huella=huella(pregunta),
                       regla=regla)
        finally:
            rag.trace_id_var.reset(token)
        return _derivado(trace_id, "La consulta contiene instrucciones sospechosas y pasa a revisión del arquitecto.")

    modelo = respaldo.elegir_modelo()
    resultado = cadena.ejecutar(pregunta, simulado=modelo.nombre != "real",
                                modelo=None if modelo.nombre == "real" else modelo)
    if resultado["error"]:
        raise ServicioNoDisponible(resultado["error"])
    if not resultado["fuentes"]:  # sin cita válida o sin contexto confiable
        return _derivado(resultado["trace_id"], resultado["respuesta"])

    token = rag.trace_id_var.set(resultado["trace_id"])  # la pausa queda en la misma traza
    try:
        _grafo.invoke(
            {"trace_id": resultado["trace_id"], "respuesta": resultado["respuesta"],
             "fuentes": resultado["fuentes"], "aprobado": False},
            config={"configurable": {"thread_id": resultado["trace_id"]}},
        )  # se detiene en interrupt(): nada llega al cliente sin la decisión del arquitecto
    finally:
        rag.trace_id_var.reset(token)
    _pendientes.add(resultado["trace_id"])
    return {
        "estado": "borrador_pendiente",
        "borrador": resultado["respuesta"],
        "trace_id": resultado["trace_id"],
        "fuentes": [{"norma": f, "estado": _estado_de(f)} for f in resultado["fuentes"]],
        "mensaje": "Borrador pendiente: el arquitecto debe aprobarlo en POST /aprobaciones antes de enviarlo.",
    }


def precalificar(sectores):
    """RF-03: la carga y la decisión de uso público las calcula Python, nunca el modelo."""
    detalle = [
        {"destino": s.destino, "superficie_m2": s.superficie_m2,
         "carga": round(calcular_carga(s.destino, s.superficie_m2), 2)}
        for s in sectores
    ]
    carga_total = round(sum(d["carga"] for d in detalle), 2)
    # Solo la carga del equipamiento decide el uso publico (OGUC 1.1.2): la vivienda no cuenta.
    carga_equipamiento = round(sum(d["carga"] for d in detalle if d["destino"] not in DESTINOS_RESIDENCIALES), 2)
    uso_publico = es_edificio_uso_publico(carga_equipamiento)
    return {"carga_total": carga_total, "uso_publico": uso_publico,
            "informe_obligatorio": uso_publico,  # LGUC 116 bis: obligatorio en edificios de uso público
            "detalle": detalle, "advertencia": ADVERTENCIA_EQUIPAMIENTO}


def decidir(trace_id, decision):
    """RF-04: reanuda el grafo pausado con la decisión del arquitecto."""
    if trace_id not in _pendientes:
        raise BorradorInexistente(trace_id)
    token = rag.trace_id_var.set(trace_id)
    try:
        final = _grafo.invoke(Command(resume=(decision == "aprobar")),
                              config={"configurable": {"thread_id": trace_id}})
    finally:
        rag.trace_id_var.reset(token)
    _pendientes.discard(trace_id)
    archivo = f"{rag.CARPETA_BANDEJA}/respuesta_{trace_id}.md" if final["aprobado"] else None
    return {"trace_id": trace_id, "estado": "aprobado" if final["aprobado"] else "rechazado",
            "archivo": archivo}
