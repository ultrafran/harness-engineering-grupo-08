"""Esquema persistente; el esquema se aplica exclusivamente con Alembic."""
from datetime import datetime
from uuid import UUID, uuid4

from sqlalchemy import BigInteger, Boolean, CheckConstraint, DateTime, ForeignKey, Identity, Index, Text, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class Ticket(Base):
    __tablename__ = "tickets"
    __table_args__ = (
        CheckConstraint("prioridad IN ('baja', 'media', 'alta', 'urgente')"),
        CheckConstraint("estado = 'abierto'"),
        CheckConstraint("nivel = 1"),
    )

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    cliente: Mapped[str] = mapped_column(Text)
    nombre: Mapped[str] = mapped_column(Text)
    contacto: Mapped[str] = mapped_column(Text)
    categoria: Mapped[str] = mapped_column(Text)
    prioridad: Mapped[str] = mapped_column(Text)
    descripcion: Mapped[str] = mapped_column(Text)
    estado: Mapped[str] = mapped_column(Text, server_default="abierto")
    nivel: Mapped[int] = mapped_column(server_default="1")
    asignado: Mapped[str | None] = mapped_column(Text, nullable=True)
    creado_en: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.clock_timestamp())
    secuencia: Mapped[int] = mapped_column(BigInteger, Identity(), unique=True)


class Usuario(Base):
    __tablename__ = "usuarios"

    id: Mapped[str] = mapped_column(Text, primary_key=True)
    nombre: Mapped[str] = mapped_column(Text)
    contacto: Mapped[str] = mapped_column(Text)
    activo: Mapped[bool] = mapped_column(Boolean, server_default="true")


class Respuesta(Base):
    __tablename__ = "respuestas"
    __table_args__ = (Index("ix_respuestas_ticket_orden", "ticket_id", "registrada_en", "secuencia"),)

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    ticket_id: Mapped[UUID] = mapped_column(ForeignKey("tickets.id", ondelete="RESTRICT"))
    autor_id: Mapped[str] = mapped_column(Text)
    texto: Mapped[str] = mapped_column(Text)
    registrada_en: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.clock_timestamp())
    secuencia: Mapped[int] = mapped_column(BigInteger, Identity(), unique=True)
