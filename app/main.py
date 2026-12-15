import logging
from contextlib import asynccontextmanager
from typing import Annotated, Literal
from uuid import UUID

from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, StringConstraints

from .db import buscar, conectar, inicializar, publico

Texto = Annotated[str, StringConstraints(min_length=1, pattern=r"^[^\x00]*[^\s\x00][^\x00]*$")]
Prioridad = Literal["baja", "media", "alta", "urgente"]
Estado = Literal["abierto"]


class Entrada(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Alta(Entrada):
    cliente: Texto
    nombre: Texto
    contacto: Texto
    categoria: Texto
    prioridad: Prioridad
    descripcion: Texto


@asynccontextmanager
async def vida(app):
    inicializar()
    yield


app = FastAPI(title="Mesa de Ayuda · Grupo 8", lifespan=vida)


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
           cliente: Texto | None = None):
    with conectar() as db:
        filas = db.execute(
            """SELECT * FROM tickets WHERE (%(estado)s::text IS NULL OR estado = %(estado)s)
               AND (%(prioridad)s::text IS NULL OR prioridad = %(prioridad)s)
               AND (%(cliente)s::text IS NULL OR cliente = %(cliente)s)
               ORDER BY orden DESC""",
            {"estado": estado, "prioridad": prioridad, "cliente": cliente},
        )
        return [publico(t) for t in filas]
