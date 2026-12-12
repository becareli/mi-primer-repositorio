"""CONTRATOS ENTRE COMPONENTES (Bloque 39): la guardia en cada empalme de la cadena.

Idea de obra: entre dos tramos de tuberia se pone una valvula de control. Si el tramo anterior
entrega algo con otra forma (un campo que no es, un tipo distinto, una lista vacia donde
no debia), la guardia corta ahi y dice QUE componente rompio el contrato, en vez de dejar que el
error aparezca tres tramos mas abajo, disfrazado de otra cosa.

Regla de privacidad (igual que errores.py): el mensaje nombra el componente y los campos,
NUNCA el valor recibido (podria traer el texto de una consulta de un cliente).
Requiere Pydantic 2 (el proyecto fija pydantic==2.14.3).
"""
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field, StrictInt, StrictStr, TypeAdapter, ValidationError


class ContratoIncumplido(Exception):
    """Un componente entrego datos que no cumplen lo acordado. Es una falla NUESTRA (500), no del cliente."""


class Fragmento(BaseModel):
    """Contrato entre `recuperar` y `construir_prompt`: un trozo de norma recuperado."""
    model_config = ConfigDict(extra="forbid")
    texto: StrictStr = Field(min_length=1)
    fuente: StrictStr = Field(min_length=1)
    estado: StrictStr


class Uso(BaseModel):
    """Contrato entre `generar` y `empaquetar`: los tokens son enteros (o no vienen).

    extra="allow": Gemini puede agregar detalles propios; lo que NO se tolera es un tipo equivocado."""
    model_config = ConfigDict(extra="allow")
    input_tokens: Optional[StrictInt] = None
    output_tokens: Optional[StrictInt] = None
    total_tokens: Optional[StrictInt] = None


def exigir(tipo, valor, componente):
    """Valida `valor` contra `tipo`. Si no cumple, lanza ContratoIncumplido SIN copiar el valor."""
    try:
        return TypeAdapter(tipo).validate_python(valor)
    except ValidationError as e:
        campos = sorted({".".join(str(p) for p in err["loc"]) or "(raiz)" for err in e.errors()})
        raise ContratoIncumplido(
            f"El componente '{componente}' rompio su contrato en: {', '.join(campos)}."
        ) from None


def fragmentos_de(documentos):
    """Convierte los Document de LangChain en dicts con la forma de `Fragmento`.

    No inventa nada: si falta la fuente llega None y la guardia lo rechaza."""
    return [{"texto": getattr(d, "page_content", None),
             "fuente": getattr(d, "metadata", {}).get("fuente"),
             "estado": getattr(d, "metadata", {}).get("estado", "sin estado")} for d in documentos]
