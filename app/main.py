import asyncio
import logging
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Annotated, Literal
from uuid import UUID

from fastapi import FastAPI, HTTPException
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, ConfigDict, StringConstraints

from .db import buscar, conectar, inicializar, publico
from .reportes import resumen
from .sla import periodico, revisar

Texto = Annotated[str, StringConstraints(min_length=1, pattern=r"^[^\x00]*[^\s\x00][^\x00]*$")]
Cliente = Annotated[Texto, StringConstraints(strip_whitespace=True)]
# PostgreSQL btrim usa solo el espacio común por defecto. Incluir los blancos Unicode
# que admite la validación para que el filtro alcance también los registros anteriores.
BLANCOS = " \t\n\r\f\v\u0085\u00a0\u1680\u2028\u2029\u202f\u205f\u3000" + "".join(
    chr(n) for n in range(0x2000, 0x200B)
)
Prioridad = Literal["baja", "media", "alta", "urgente"]
Estado = Literal["abierto", "cerrado"]


class Entrada(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Alta(Entrada):
    cliente: Cliente
    nombre: Texto
    contacto: Texto
    categoria: Texto
    prioridad: Prioridad
    descripcion: Texto


@asynccontextmanager
async def vida(app):
    inicializar()
    async with asyncio.TaskGroup() as tareas:
        reloj = tareas.create_task(periodico())
        try:
            yield
        finally:
            reloj.cancel()


app = FastAPI(title="Mesa de Ayuda · Grupo 8", lifespan=vida)


ui = Path(__file__).with_name("ui")
app.mount("/ui", StaticFiles(directory=ui), name="ui")


@app.get("/", include_in_schema=False)
def bandeja():
    return FileResponse(ui / "index.html")


@app.exception_handler(RequestValidationError)
async def invalido(request, exc):
    return JSONResponse(status_code=422, content={"detail": "Datos inválidos"})


@app.post("/tickets", status_code=201)
def crear(datos: Alta):
    with conectar() as db:
        ticket = db.execute(
            """INSERT INTO tickets (cliente, nombre, contacto, categoria, prioridad, descripcion)
               VALUES (%(cliente)s, %(nombre)s, %(contacto)s, %(categoria)s,
                       %(prioridad)s, %(descripcion)s) RETURNING *""",
            datos.model_dump(),
        ).fetchone()
    logging.getLogger("mesa").info("ticket creado id=%s", ticket["id"])
    return publico(ticket)


@app.get("/tickets/{ticket_id}")
def consultar(ticket_id: UUID):
    with conectar() as db:
        return publico(buscar(db, ticket_id))


@app.get("/tickets")
def listar(estado: Estado | None = None, prioridad: Prioridad | None = None,
           cliente: Cliente | None = None):
    with conectar() as db:
        filas = db.execute(
            """SELECT * FROM tickets WHERE (%(estado)s::text IS NULL OR estado = %(estado)s)
               AND (%(prioridad)s::text IS NULL OR prioridad = %(prioridad)s)
               AND (%(cliente)s::text IS NULL OR btrim(cliente, %(blancos)s) = %(cliente)s)
               ORDER BY orden DESC""",
            {"estado": estado, "prioridad": prioridad, "cliente": cliente, "blancos": BLANCOS},
        )
        return [publico(t) for t in filas]


class Asignacion(Entrada):
    responsable: Texto


class Respuesta(Entrada):
    texto: Texto


@app.put("/tickets/{ticket_id}/asignacion")
def asignar(ticket_id: UUID, datos: Asignacion):
    with conectar() as db:
        buscar(db, ticket_id, bloquear=True)
        return publico(db.execute(
            "UPDATE tickets SET asignado = %s WHERE id = %s RETURNING *",
            (datos.responsable, ticket_id),
        ).fetchone())


@app.post("/tickets/{ticket_id}/respuestas", status_code=201)
def responder(ticket_id: UUID, datos: Respuesta):
    with conectar() as db:
        ticket = buscar(db, ticket_id, bloquear=True)
        if not ticket["asignado"]:
            raise HTTPException(409, "Falta asignar responsable")
        return publico(db.execute(
            """UPDATE tickets SET primera_respuesta = coalesce(primera_respuesta, statement_timestamp()),
               respuestas = respuestas || jsonb_build_object(
                   'autor', asignado, 'texto', %s::text, 'fecha', statement_timestamp())
               WHERE id = %s RETURNING *""", (datos.texto, ticket_id),
        ).fetchone())


@app.post("/tickets/{ticket_id}/cerrar")
def cerrar(ticket_id: UUID):
    with conectar() as db:
        buscar(db, ticket_id, bloquear=True)
        return publico(db.execute(
            """UPDATE tickets SET estado = 'cerrado', cerrado = statement_timestamp(),
               respuesta_vencida = primera_respuesta IS NULL OR primera_respuesta > vence_respuesta,
               resolucion_vencida = statement_timestamp() > vence_resolucion,
               nombre = NULL, contacto = NULL WHERE id = %s RETURNING *""", (ticket_id,),
        ).fetchone())


@app.post("/tickets/{ticket_id}/escalar")
def escalar(ticket_id: UUID):
    with conectar() as db:
        ticket = buscar(db, ticket_id, bloquear=True)
        if ticket["nivel"] == 3:
            raise HTTPException(409, "Nivel máximo alcanzado")
        return publico(db.execute(
            "UPDATE tickets SET nivel = nivel + 1 WHERE id = %s RETURNING *", (ticket_id,),
        ).fetchone())


@app.post("/sla/revisar")
def revisar_sla():
    return {"actualizados": revisar()}


@app.get("/reportes")
def reportes():
    return resumen()
