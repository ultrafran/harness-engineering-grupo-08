"""Operaciones transaccionales de tickets, independientes de HTTP."""
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Ticket
from app.schemas import TicketIn, TicketOut


def crear(session: Session, entrada: TicketIn) -> TicketOut:
    # El retorno solo ocurre si el commit termina; cualquier excepción revierte.
    with session.begin():
        ticket = Ticket(**entrada.model_dump())
        session.add(ticket)
        session.flush()
        result = TicketOut.model_validate(ticket)
    return result


def consultar(session: Session, identifier: UUID) -> Ticket | None:
    return session.get(Ticket, identifier)


def listar(session: Session, filters: dict[str, str]) -> list[Ticket]:
    query = select(Ticket)
    for field, value in filters.items():
        query = query.where(getattr(Ticket, field) == value)
    query = query.order_by(Ticket.creado_en.desc(), Ticket.secuencia.desc())
    return list(session.scalars(query))
