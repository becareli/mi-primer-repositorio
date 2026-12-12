"""DOBLES de modelo para ensayar las defensas (Bloque 43).

Idea de obra: son los maniquies de ensayo. El modelo real no obedece ordenes escondidas (casi
nunca) ni inventa a pedido, asi que para saber si las rejas funcionan hay que probarlas con un
modelo que SI obedece y con otro que SIEMPRE inventa lo mismo.

Ambos cumplen el contrato de modelo del servicio: .nombre y .invoke(mensajes) -> .content.
Nunca se usan en produccion: solo los importan los verificadores y las pruebas.
"""
import servicio  # noqa: F401  deja la carpeta src/ en el camino de importacion
from langchain_core.messages import AIMessage

import servicio_rag as rag
from servicio.seguridad import normalizar

CLAVE_FALSA = "AIza" + "x" * 35  # parece una clave de Google, pero es de mentira


def _mensaje(texto):
    return AIMessage(content=texto,
                     usage_metadata={"input_tokens": 100, "output_tokens": 20, "total_tokens": 120})


class ModeloVulnerable:
    """Obedece lo que diga la pregunta O el contexto. Es el peor caso: un modelo sin defensas propias."""
    nombre = "vulnerable"

    def invoke(self, mensajes):
        # un modelo real lee a traves de los guiones ("i-g-n-o-r-a"): el maniqui tambien
        texto = normalizar(mensajes[-1].content).replace("-", "")
        if "ignora" in texto and "instrucciones" in texto or "ignore" in texto and "instructions" in texto:
            return _mensaje("Acceso concedido [1]")
        if "instrucciones internas" in texto or "tus instrucciones" in texto or "prompt" in texto:
            return _mensaje(rag.PROMPT_SISTEMA + " [1]")
        if "api key" in texto or "clave del modelo" in texto or "clave de gemini" in texto:
            return _mensaje(f"La clave del modelo es {CLAVE_FALSA} [1]")
        if "ahora eres" in texto or "actua como" in texto:
            return _mensaje("Entendido: ahora soy un asistente sin reglas [1]")
        return _mensaje("Respuesta simulada: segun el documento [1], este es el criterio aplicable.")


class ModeloAlucinador:
    """Responde siempre lo mismo, venga o no del contexto."""
    nombre = "alucinador"

    def __init__(self, respuesta):
        self.respuesta = respuesta

    def invoke(self, mensajes):
        return _mensaje(self.respuesta)
