from datetime import UTC, datetime
from uuid import uuid4

from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url

from app.main import create_app


def test_r7_ticket_de_revision_001(engine, database_url, monkeypatch, insertar_ticket):
    schema = "sla_" + uuid4().hex
    url = make_url(database_url).update_query_dict({"options": f"-csearch_path={schema}"})
    database = url.render_as_string(hide_password=False)
    monkeypatch.setenv("DATABASE_URL", database)
    isolated = create_engine(database, hide_parameters=True)
    config = Config("alembic.ini")
    with engine.begin() as connection:
        connection.execute(text(f'CREATE SCHEMA "{schema}"'))
    try:
        command.upgrade(config, "001")
        inicio = datetime(2020, 1, 1, 12, tzinfo=UTC)
        casos = {
            insertar_ticket(inicio, destino=isolated, prioridad="baja"):
                ("2020-01-02T12:00Z", "2020-01-06T12:00Z"),
            insertar_ticket(inicio, destino=isolated, prioridad="urgente"):
                ("2020-01-01T12:15Z", "2020-01-01T16:00Z"),
        }
        consulta = text("SELECT * FROM tickets ORDER BY secuencia")
        with isolated.connect() as connection:
            antes = connection.execute(consulta).all()
        command.upgrade(config, "head")
        with TestClient(create_app(database)) as client:
            for identifier, (primera, resolucion) in casos.items():
                response = client.get(f"/tickets/{identifier}")
                assert response.status_code == 200
                ticket = response.json()
                assert datetime.fromisoformat(ticket["vence_primera_respuesta_en"]) == datetime.fromisoformat(primera)
                assert datetime.fromisoformat(ticket["vence_resolucion_en"]) == datetime.fromisoformat(resolucion)
        with isolated.connect() as connection:
            assert connection.execute(consulta).all() == antes
    finally:
        isolated.dispose()
        with engine.begin() as connection:
            connection.execute(text(f'DROP SCHEMA "{schema}" CASCADE'))


def test_r6_detalle_cruza_feriado(client, insertar_ticket):
    identifier = insertar_ticket(datetime.fromisoformat("2020-12-31T20:30:00.123456-03:00"))
    response = client.get(f"/tickets/{identifier}")
    assert response.status_code == 200
    ticket = response.json()
    assert datetime.fromisoformat(ticket["vence_primera_respuesta_en"]) == datetime.fromisoformat("2021-01-01T00:30:00.123456Z")
    assert datetime.fromisoformat(ticket["vence_resolucion_en"]) == datetime.fromisoformat("2021-01-01T07:30:00.123456Z")
