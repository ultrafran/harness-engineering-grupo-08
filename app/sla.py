"""Plazos de MDA-4 en horas corridas desde la creación del ticket."""
from datetime import UTC, datetime, timedelta
from typing import NamedTuple


class Vencimientos(NamedTuple):
    primera_respuesta: datetime
    resolucion: datetime


_PLAZOS = {
    "urgente": (timedelta(minutes=15), timedelta(hours=4)),
    "alta": (timedelta(hours=1), timedelta(hours=8)),
    "media": (timedelta(hours=4), timedelta(hours=72)),
    "baja": (timedelta(hours=24), timedelta(hours=120)),
}


def vencimientos(prioridad: str, creado_en: datetime) -> Vencimientos:
    if creado_en.utcoffset() is None:
        raise ValueError("Se requiere una fecha de creación con zona horaria")
    if prioridad not in _PLAZOS:
        raise ValueError("Prioridad desconocida")
    inicio = creado_en.astimezone(UTC)
    respuesta, resolucion = _PLAZOS[prioridad]
    return Vencimientos(inicio + respuesta, inicio + resolucion)
