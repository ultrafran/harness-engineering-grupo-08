"""Fixtures de MDA-2 con consultas independientes y catálogo real por defecto."""
import pytest
from sqlalchemy import text


@pytest.fixture
def ticket(client, datos):
    response = client.post("/tickets", json=datos)
    assert response.status_code == 201
    return response.json()


@pytest.fixture
def snapshot(engine):
    def read():
        with engine.connect() as connection:
            return {
                table: [dict(row) for row in connection.execute(text(f"SELECT * FROM {table} ORDER BY id")).mappings()]
                for table in ("tickets", "respuestas")
            }
    return read


@pytest.fixture
def ocupado(client, ticket):
    identifier = ticket["id"]
    assigned = client.put(f"/tickets/{identifier}/asignacion", json={"persona_id": "persona-001"})
    assert assigned.status_code == 200, assigned.text
    response = client.post(f"/tickets/{identifier}/respuestas", json={"autor_id": "persona-002", "texto": "Respuesta previa"})
    assert response.status_code == 201, response.text
    return ticket
