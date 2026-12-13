"""El CONTRATO del servicio: qué entra y qué sale de cada endpoint (modelos de Pydantic).

Idea de obra: es el cuadro de especificaciones técnicas. Quien llama a la API lo lee
en /docs y sabe qué enviar y qué recibirá, sin mirar el código por dentro.
"""
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from carga_ocupacion import TABLA_M2_POR_PERSONA

# Los destinos válidos son exactamente las claves de la tabla del Art. 4.2.4 de la OGUC.
# Un destino que no está en la tabla se rechaza solo (error 422), sin código extra.
Destino = Literal[tuple(TABLA_M2_POR_PERSONA)]  # type: ignore[valid-type]


# --- POST /consultas (RF-01, RF-02) ----------------------------------------------------
class Consulta(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)  # recorta espacios: "   " queda vacío y se rechaza

    pregunta: str = Field(
        min_length=3,
        max_length=1000,
        description="Pregunta del usuario sobre normativa de edificación, entre 3 y 1000 caracteres.",
        examples=["¿Qué es un edificio de uso público?"],
    )


class Fuente(BaseModel):
    norma: str = Field(description="Norma del corpus que respalda el borrador (artículo y circular).")
    estado: str = Field(
        description="Estado de verificación de la norma: VERIFICADO, LECTURA, PENDIENTE o CRITERIO."
    )


class Borrador(BaseModel):
    estado: Literal["borrador_pendiente", "derivado_al_arquitecto"] = Field(
        description="borrador_pendiente: espera la aprobación del arquitecto. "
        "derivado_al_arquitecto: no hay cita válida o el contexto no es confiable; no se genera borrador."
    )
    borrador: str = Field(description="Texto del borrador con la norma citada; vacío si la consulta se derivó.")
    trace_id: str = Field(description="Folio de la consulta. Se usa en POST /aprobaciones y en los registros.")
    fuentes: list[Fuente] = Field(description="Normas citadas por el borrador; vacía si no hay.")
    mensaje: str = Field(description="Explicación para quien consulta: qué pasa ahora con la consulta.")


# --- POST /precalificaciones (RF-03) ---------------------------------------------------
class Sector(BaseModel):
    destino: Destino = Field(
        description="Destino del sector, tal como aparece en la tabla de carga de ocupación (OGUC 4.2.4).",
        examples=["oficinas"],
    )
    superficie_m2: float = Field(
        gt=0, description="Superficie del sector en m², mayor que cero.", examples=[1500]
    )


class Precalificacion(BaseModel):
    sectores: list[Sector] = Field(
        min_length=1, description="Sectores del proyecto con su destino y superficie."
    )


class DetalleSector(BaseModel):
    destino: str = Field(description="Destino del sector.")
    superficie_m2: float = Field(description="Superficie del sector en m².")
    carga: float = Field(description="Personas del sector: superficie dividida por los m² por persona de la tabla.")


class ResultadoPrecalificacion(BaseModel):
    carga_total: float = Field(description="Carga de ocupación total del proyecto, en personas.")
    uso_publico: bool = Field(description="True si la carga de los sectores de equipamiento supera las 100 personas (exactamente 100 no). La vivienda no cuenta (OGUC art. 1.1.2).")
    informe_obligatorio: bool = Field(
        description="True si el informe favorable del revisor independiente es obligatorio (edificio de uso público). Hoy es siempre igual a uso_publico."
    )
    detalle: list[DetalleSector] = Field(description="Carga calculada sector por sector.")
    advertencia: str = Field(description="Condición que el arquitecto confirma antes de comunicar el resultado.")


# --- POST /aprobaciones (RF-04) --------------------------------------------------------
class Decision(BaseModel):
    trace_id: str = Field(
        pattern=r"^trace-[0-9a-f]{8}$",
        description="Folio del borrador pendiente, tal como lo devolvió POST /consultas: 'trace-' y 8 caracteres hexadecimales.",
        examples=["trace-1a2b3c4d"],
    )
    decision: Literal["aprobar", "rechazar"] = Field(
        description="aprobar deja el borrador listo para enviar al cliente; rechazar no envía nada.",
        examples=["aprobar"],
    )


class ResultadoDecision(BaseModel):
    trace_id: str = Field(description="Folio del borrador resuelto.")
    estado: Literal["aprobado", "rechazado"] = Field(description="Decisión registrada.")
    archivo: str | None = Field(
        description="Ruta del borrador aprobado en bandeja_salida/; vacío si se rechazó."
    )


# --- Forma ÚNICA de todos los errores (Bloque 36) --------------------------------------
class CampoInvalido(BaseModel):
    campo: str = Field(description="Campo que no cumple la regla.")
    problema: str = Field(description="Qué regla incumple.")


class ErrorRespuesta(BaseModel):
    codigo: str = Field(description="Código estable del error, para que un programa lo compare.")
    mensaje: str = Field(description="Explicación legible del error.")
    campos: list[CampoInvalido] | None = Field(default=None, description="Detalle por campo, si aplica.")
