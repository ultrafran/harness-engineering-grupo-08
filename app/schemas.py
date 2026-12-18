"""Contratos públicos; los valores originales no se normalizan."""
from typing import Annotated, Literal
from uuid import UUID

from pydantic import AfterValidator, AwareDatetime, BaseModel, ConfigDict, StrictStr

Prioridad = Literal["baja", "media", "alta", "urgente"]


def no_vacio(value: str) -> str:
    if not value.strip():
        raise ValueError("texto_vacio")
    return value


Texto = Annotated[StrictStr, AfterValidator(no_vacio)]


class TicketIn(BaseModel):
    model_config = ConfigDict(extra="forbid")

    cliente: Texto
    nombre: Texto
    contacto: Texto
    categoria: Texto
    prioridad: Prioridad
    descripcion: Texto


class TicketOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    cliente: str
    nombre: str
    contacto: str
    categoria: str
    prioridad: Prioridad
    descripcion: str
    estado: Literal["abierto"]
    nivel: Literal[1]
    asignado: None
    vence_primera_respuesta_en: AwareDatetime
    vence_resolucion_en: AwareDatetime
