from datetime import UTC, datetime, timedelta

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import text

from app.main import create_app


@pytest.fixture(params=[
    ("urgente", 15, 4), ("alta", 60, 8), ("media", 240, 72), ("baja", 1440, 120),
])
def alta(request, client, datos, engine):
    prioridad, minutos, horas = request.param
    response = client.post("/tickets", json={**datos, "prioridad": prioridad})
    assert response.status_code == 201
    ticket = response.json()
    with engine.connect() as connection:
        inicio = connection.execute(
            text("SELECT creado_en FROM tickets WHERE id = :id"), {"id": ticket["id"]}
        ).scalar_one()
    return ticket, inicio, minutos, horas


def test_r1_alta_primera_respuesta(alta):
    ticket, inicio, minutos, _ = alta
    assert datetime.fromisoformat(ticket["vence_primera_respuesta_en"]) == inicio + timedelta(minutes=minutos)


def test_r2_alta_resolucion(alta):
    ticket, inicio, _, horas = alta
    assert datetime.fromisoformat(ticket["vence_resolucion_en"]) == inicio + timedelta(hours=horas)


def test_r3_alta_dos_fechas(alta):
    ticket, *_ = alta
    primera = datetime.fromisoformat(ticket["vence_primera_respuesta_en"])
    resolucion = datetime.fromisoformat(ticket["vence_resolucion_en"])
    assert primera.tzinfo and resolucion.tzinfo
    assert primera < resolucion


def test_r4_detalle_estable(alta, client, database_url):
    ticket, *_ = alta
    ruta = f"/tickets/{ticket['id']}"
    assert client.get(ruta).json() == ticket
    with TestClient(create_app(database_url)) as nuevo:
        assert nuevo.get(ruta).json() == ticket


@pytest.mark.parametrize("horas", [2, 10])
def test_r4_detalle_con_plazos_transcurridos(client, insertar_ticket, horas):
    inicio = datetime.now(UTC) - timedelta(hours=horas)
    identifier = insertar_ticket(inicio, prioridad="alta")
    for _ in range(2):
        ticket = client.get(f"/tickets/{identifier}").json()
        assert datetime.fromisoformat(ticket["vence_primera_respuesta_en"]) == inicio + timedelta(hours=1)
        assert datetime.fromisoformat(ticket["vence_resolucion_en"]) == inicio + timedelta(hours=8)
