"""API de tickets; errores y logs no incluyen valores recibidos."""
import logging
import os
from contextlib import asynccontextmanager
from typing import Annotated
from uuid import UUID

from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app import tickets
from app.catalogo import CatalogoIndisponible, CatalogoPostgres
from app.schemas import AsignacionIn, AsignacionOut, Prioridad, RespuestaIn, RespuestaOut, TicketDetalle, TicketIn, TicketOut

logger = logging.getLogger("mesa")


def create_app(database_url: str | None = None) -> FastAPI:
    engine = create_engine(
        database_url or os.environ["DATABASE_URL"],
        hide_parameters=True, echo=False, pool_pre_ping=True,
        connect_args={"connect_timeout": 5},
    )

    @asynccontextmanager
    async def lifespan(app):
        yield
        engine.dispose()

    app = FastAPI(title="Mesa de Ayuda", lifespan=lifespan)
    app.state.engine = engine
    app.state.catalogo = CatalogoPostgres(engine)

    @app.middleware("http")
    async def safe_errors(request: Request, call_next):
        try:
            response = await call_next(request)
        except Exception:
            # No exc_info: las excepciones del driver pueden contener datos.
            logger.error("request_failed")
            return JSONResponse(status_code=500, content={"detail": {"code": "internal_error"}})
        logger.info("request_completed status=%s", response.status_code)
        return response

    @app.exception_handler(RequestValidationError)
    async def invalid_input(request: Request, exc: RequestValidationError):
        # Ni input ni loc: una clave extra también puede contener datos personales.
        return JSONResponse(status_code=422, content={"detail": {"code": "invalid_input"}})

    @app.exception_handler(CatalogoIndisponible)
    async def catalogo_indisponible(request: Request, exc: CatalogoIndisponible):
        return JSONResponse(status_code=503, content={"detail": {"code": "catalogo_indisponible"}})

    @app.exception_handler(tickets.TicketNoExiste)
    async def ticket_inexistente(request: Request, exc: tickets.TicketNoExiste):
        return JSONResponse(status_code=404, content={"detail": {"code": "not_found"}})

    @app.exception_handler(tickets.PersonaNoExiste)
    async def persona_inexistente(request: Request, exc: tickets.PersonaNoExiste):
        return JSONResponse(status_code=422, content={"detail": {"code": "persona_inexistente"}})

    def database_session():
        with Session(engine) as session:
            yield session

    Database = Annotated[Session, Depends(database_session)]

    @app.post("/tickets", response_model=TicketOut, status_code=201)
    def create_ticket(entrada: TicketIn, session: Database):
        return tickets.crear(session, entrada)

    @app.get("/tickets", response_model=list[TicketOut])
    def list_tickets(request: Request, session: Database,
                     estado: str | None = None, prioridad: Prioridad | None = None,
                     cliente: str | None = None):
        params = request.query_params
        allowed = {"estado", "prioridad", "cliente"}
        if (set(params) - allowed or any(len(params.getlist(k)) != 1 for k in params)
                or (estado is not None and estado != "abierto")):
            raise HTTPException(422, detail={"code": "invalid_query"})
        filters = {k: v for k, v in {"estado": estado, "prioridad": prioridad, "cliente": cliente}.items() if v is not None}
        return tickets.listar(session, filters)

    @app.get("/tickets/{identifier}", response_model=TicketDetalle)
    def get_ticket(identifier: str, session: Database):
        try:
            parsed = UUID(identifier)
        except ValueError:
            raise HTTPException(404, detail={"code": "not_found"}) from None
        ticket = tickets.consultar(session, parsed)
        if ticket is None:
            raise HTTPException(404, detail={"code": "not_found"})
        return ticket

    def ticket_id(identifier: str) -> UUID:
        try:
            return UUID(identifier)
        except ValueError:
            raise HTTPException(404, detail={"code": "not_found"}) from None

    @app.put("/tickets/{identifier}/asignacion", response_model=AsignacionOut)
    def assign_ticket(identifier: str, entrada: AsignacionIn, request: Request, session: Database):
        return tickets.asignar(session, ticket_id(identifier), entrada.persona_id, request.app.state.catalogo)

    @app.post("/tickets/{identifier}/respuestas", response_model=RespuestaOut, status_code=201)
    def answer_ticket(identifier: str, entrada: RespuestaIn, request: Request, session: Database):
        return tickets.responder(session, ticket_id(identifier), entrada, request.app.state.catalogo)

    return app


app = create_app()
