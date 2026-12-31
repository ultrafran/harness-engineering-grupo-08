"""Operaciones transaccionales; una escritura confirmada por solicitud."""
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.catalogo import Catalogo
from app.models import Respuesta, Ticket
from app.schemas import AsignacionOut, RespuestaIn, RespuestaOut, TicketDetalle, TicketIn, TicketOut


class TicketNoExiste(Exception):
    pass


class PersonaNoExiste(Exception):
    pass


def crear(session: Session, entrada: TicketIn) -> TicketOut:
    with session.begin():
        ticket = Ticket(**entrada.model_dump())
        session.add(ticket)
        session.flush()
        result = TicketOut.model_validate(ticket)
    return result


def consultar(session: Session, identifier: UUID) -> TicketDetalle | None:
    ticket = session.get(Ticket, identifier)
    if ticket is None:
        return None
    answers = session.scalars(select(Respuesta).where(Respuesta.ticket_id == identifier)
                              .order_by(Respuesta.registrada_en, Respuesta.secuencia))
    return TicketDetalle(**TicketOut.model_validate(ticket).model_dump(),
                         respuestas=[RespuestaOut.model_validate(answer) for answer in answers])


def listar(session: Session, filters: dict[str, str]) -> list[Ticket]:
    query = select(Ticket)
    for field, value in filters.items():
        query = query.where(getattr(Ticket, field) == value)
    return list(session.scalars(query.order_by(Ticket.creado_en.desc(), Ticket.secuencia.desc())))


def _validar_escritura(session: Session, identifier: UUID, persona_id: str, catalogo: Catalogo) -> None:
    # La lectura preliminar termina y libera su conexión antes de consultar el catálogo.
    # Es importante incluso con el catálogo local: no requiere dos conexiones por petición.
    with session.begin():
        if session.get(Ticket, identifier) is None:
            raise TicketNoExiste()
    if not catalogo.existe(persona_id):
        raise PersonaNoExiste()


def _ticket_bloqueado(session: Session, identifier: UUID) -> Ticket:
    ticket = session.scalar(select(Ticket).where(Ticket.id == identifier).with_for_update()
                            .execution_options(populate_existing=True))
    if ticket is None:
        raise TicketNoExiste()
    return ticket


def asignar(session: Session, identifier: UUID, persona_id: str, catalogo: Catalogo) -> AsignacionOut:
    _validar_escritura(session, identifier, persona_id, catalogo)
    with session.begin():
        ticket = _ticket_bloqueado(session, identifier)
        ticket.asignado = persona_id
        result = AsignacionOut(asignado=persona_id)
    return result


def responder(session: Session, identifier: UUID, entrada: RespuestaIn, catalogo: Catalogo) -> RespuestaOut:
    _validar_escritura(session, identifier, entrada.autor_id, catalogo)
    with session.begin():
        _ticket_bloqueado(session, identifier)
        answer = Respuesta(ticket_id=identifier, **entrada.model_dump())
        session.add(answer)
        session.flush()
        result = RespuestaOut.model_validate(answer)
    return result
