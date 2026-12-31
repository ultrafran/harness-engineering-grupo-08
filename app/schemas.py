"""Contratos públicos; los valores originales no se normalizan."""
from datetime import datetime
from typing import Annotated, Literal
from uuid import UUID

from pydantic import AfterValidator, BaseModel, ConfigDict, StrictStr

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
    asignado: str | None


class AsignacionIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    persona_id: Texto


class AsignacionOut(BaseModel):
    asignado: str


class RespuestaIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    autor_id: Texto
    texto: Texto


class RespuestaOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    texto: str
    autor_id: str
    registrada_en: datetime


class TicketDetalle(TicketOut):
    respuestas: list[RespuestaOut]
