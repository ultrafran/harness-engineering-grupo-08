import asyncio
import logging

import psycopg

from .db import conectar


def revisar(instante=None):
    """Revalidar las marcas en la propia escritura, aun si otro revisor llega primero."""
    with conectar() as db:
        resultado = db.execute(
            """UPDATE tickets SET
                 respuesta_vencida = respuesta_vencida OR
                    coalesce(primera_respuesta, %(ahora)s::timestamptz, statement_timestamp()) > vence_respuesta,
                 resolucion_vencida = resolucion_vencida OR
                    coalesce(%(ahora)s::timestamptz, statement_timestamp()) > vence_resolucion,
                 nivel = least(nivel + 1, 3)
               WHERE estado = 'abierto' AND (
                 (NOT respuesta_vencida AND
                    coalesce(primera_respuesta, %(ahora)s::timestamptz, statement_timestamp()) > vence_respuesta)
                 OR (NOT resolucion_vencida AND
                    coalesce(%(ahora)s::timestamptz, statement_timestamp()) > vence_resolucion)
               )""",
            {"ahora": instante},
        )
        return resultado.rowcount


async def periodico(intervalo=60):
    while True:
        await asyncio.sleep(intervalo)
        try:
            await asyncio.to_thread(revisar)
        except psycopg.Error:
            logging.getLogger("mesa").error("Error de base al comprobar SLA. Se reintentará.")
