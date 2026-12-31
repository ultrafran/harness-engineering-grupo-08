"""Puerto de catálogo y adaptador de solo lectura a la tabla usuarios."""
from typing import Protocol

from sqlalchemy import Engine, select
from sqlalchemy.exc import SQLAlchemyError

from app.models import Usuario


class CatalogoIndisponible(Exception):
    pass


class Catalogo(Protocol):
    def existe(self, persona_id: str) -> bool: ...


class CatalogoPostgres:
    def __init__(self, engine: Engine):
        self.engine = engine

    def existe(self, persona_id: str) -> bool:
        try:
            with self.engine.connect() as connection:
                return bool(connection.scalar(select(select(Usuario.id).where(Usuario.id == persona_id).exists())))
        except SQLAlchemyError:
            # No propagar parámetros ni texto crudo del driver como error público.
            raise CatalogoIndisponible() from None
