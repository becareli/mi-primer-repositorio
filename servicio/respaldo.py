"""ELECCION DEL MODELO Y SU COMPONENTE DE RESPALDO (Bloque 41).

Idea de obra: si el montacargas definitivo aun no llega, se puede subir el material con un
montacargas provisorio... siempre que este PINTADO de otro color y que alguien haya firmado que se use.
Aqui el montacargas definitivo es Gemini (modelo real) y el provisorio es el respaldo: un modelo
simulado que cumple el mismo contrato, se activa solo si alguien lo permite a proposito y siempre
se ve en /salud.

Contrato de un modelo (el que ya usa la cadena): invoke(mensajes) -> objeto con .content (texto o
lista de bloques) y, si lo informa, .usage_metadata (dict de tokens enteros). Ademas, un .nombre.
"""
import servicio_rag as rag
from servicio import config


class ModeloNoDisponible(Exception):
    """El modelo pedido no puede responder ahora."""


class ModeloSimulado(rag.ModeloSimulado):
    """El simulado de siempre, ahora con nombre para poder mostrarlo."""
    nombre = "simulado"


class ModeloRespaldo(rag.ModeloSimulado):
    """Reemplaza al modelo real mientras no este disponible. Solo entra si alguien lo permite."""
    nombre = "respaldo"


class ModeloReal:
    """Gemini. El cliente existe (rag.crear_componentes), pero nunca se probo aqui con una clave real."""
    nombre = "real"

    @staticmethod
    def motivo_no_disponible():
        """Devuelve por que no se puede usar, o None si se puede. Nombra la variable, nunca su valor."""
        if not config.modelo_configurado():
            return "falta GEMINI_API_KEY"
        return None

    def invoke(self, mensajes):
        motivo = self.motivo_no_disponible()
        if motivo:
            raise ModeloNoDisponible(motivo)
        return rag.crear_componentes(False)[1].invoke(mensajes)


def elegir_modelo():
    """Devuelve el modelo que atiende ahora, o falla A LA VISTA. Nunca activa el respaldo por su cuenta."""
    try:
        pedido = config.modelo_pedido()
    except config.ConfiguracionIncompleta as error:
        raise ModeloNoDisponible(str(error)) from error
    if pedido != "real":
        return ModeloSimulado()
    motivo = ModeloReal.motivo_no_disponible()
    if motivo is None:
        return ModeloReal()
    if config.respaldo_permitido():
        return ModeloRespaldo()
    raise ModeloNoDisponible(motivo)
