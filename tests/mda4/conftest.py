from uuid import uuid4

import pytest
from sqlalchemy import insert

from app.models import Ticket


@pytest.fixture
def insertar_ticket(engine, datos):
    def insertar(creado_en, *, destino=engine, **campos):
        identifier = uuid4()
        with destino.begin() as connection:
            connection.execute(insert(Ticket).values(
                id=identifier, creado_en=creado_en, **{**datos, **campos}
            ))
        return str(identifier)

    return insertar
