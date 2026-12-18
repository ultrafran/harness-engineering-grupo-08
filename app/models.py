"""Esquema persistente; el esquema se aplica exclusivamente con Alembic."""
from datetime import datetime
from uuid import UUID, uuid4

from sqlalchemy import BigInteger, CheckConstraint, DateTime, Identity, Text, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

from app.sla import vencimientos


class Base(DeclarativeBase):
    pass


class Ticket(Base):
    __tablename__ = "tickets"
    __table_args__ = (
        CheckConstraint("prioridad IN ('baja', 'media', 'alta', 'urgente')"),
        CheckConstraint("estado = 'abierto'"),
        CheckConstraint("nivel = 1"),
        CheckConstraint("asignado IS NULL"),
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

    @property
    def vence_primera_respuesta_en(self) -> datetime:
        return vencimientos(self.prioridad, self.creado_en).primera_respuesta

    @property
    def vence_resolucion_en(self) -> datetime:
        return vencimientos(self.prioridad, self.creado_en).resolucion
