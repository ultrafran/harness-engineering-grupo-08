"""Upgrade incremental y downgrade seguro sobre un esquema independiente."""
from uuid import uuid4

import pytest
from alembic import command
from alembic.config import Config
from sqlalchemy import create_engine, inspect, text
from sqlalchemy.engine import make_url


@pytest.fixture
def isolated(engine, database_url, monkeypatch):
    schema = "mda2_" + uuid4().hex
    with engine.begin() as connection:
        connection.execute(text(f'CREATE SCHEMA "{schema}"'))
    url = make_url(database_url).update_query_dict({"options": f"-csearch_path={schema}"})
    monkeypatch.setenv("DATABASE_URL", url.render_as_string(hide_password=False))
    migrated = create_engine(url, hide_parameters=True)
    try:
        yield migrated, Config("alembic.ini")
    finally:
        migrated.dispose()
        with engine.begin() as connection:
            connection.execute(text(f'DROP SCHEMA "{schema}" CASCADE'))


def test_r11_migracion_preserva_ticket_001(isolated):
    engine, config = isolated
    command.upgrade(config, "001")
    identifier = uuid4()
    with engine.begin() as connection:
        connection.execute(text("""INSERT INTO tickets (id,cliente,nombre,contacto,categoria,prioridad,descripcion)
            VALUES (:id,'ACME','Persona sintética','interno','acceso','alta','pedido')"""), {"id": identifier})
    with engine.connect() as connection:
        before = dict(connection.execute(text("SELECT * FROM tickets")).mappings().one())
    command.upgrade(config, "head")
    assert inspect(engine).has_table("respuestas")
    assert inspect(engine).has_table("usuarios")
    with engine.connect() as connection:
        assert dict(connection.execute(text("SELECT * FROM tickets")).mappings().one()) == before
        assert connection.scalar(text("SELECT count(*) FROM respuestas")) == 0
    with engine.begin() as connection:
        connection.execute(text("UPDATE tickets SET asignado='persona-001'"))
    with pytest.raises(RuntimeError, match="downgrade"):
        command.downgrade(config, "001")
    assert inspect(engine).has_table("respuestas")
    with engine.begin() as connection:
        connection.execute(text("UPDATE tickets SET asignado=NULL"))
    command.downgrade(config, "001")
    assert not inspect(engine).has_table("respuestas")
    command.upgrade(config, "head")
    assert inspect(engine).has_table("respuestas")


def test_r5_respuesta_no_huerfana_e_identidad_unica(isolated):
    from sqlalchemy.exc import IntegrityError

    engine, config = isolated
    command.upgrade(config, "head")
    identifier, answer_id = uuid4(), uuid4()
    insert_answer = text("INSERT INTO respuestas (id,ticket_id,autor_id,texto) VALUES (:id,:ticket,'persona-001','Respuesta sintética')")
    with pytest.raises(IntegrityError), engine.begin() as connection:
        connection.execute(insert_answer, {"id": answer_id, "ticket": identifier})
    with engine.begin() as connection:
        connection.execute(text("""INSERT INTO tickets (id,cliente,nombre,contacto,categoria,prioridad,descripcion)
            VALUES (:id,'ACME','Sintético','interno','acceso','alta','pedido')"""), {"id": identifier})
        connection.execute(insert_answer, {"id": answer_id, "ticket": identifier})
    with pytest.raises(IntegrityError), engine.begin() as connection:
        connection.execute(insert_answer, {"id": answer_id, "ticket": identifier})
    with pytest.raises(RuntimeError, match="downgrade"):
        command.downgrade(config, "001")
    with engine.connect() as connection:
        assert connection.scalar(text("SELECT count(*) FROM respuestas")) == 1


def test_r11_downgrade_no_borra_usuarios(isolated):
    from app.seed import seed_usuarios

    engine, config = isolated
    command.upgrade(config, "head")
    assert seed_usuarios(engine) == 10
    with pytest.raises(RuntimeError, match="downgrade"):
        command.downgrade(config, "001")
    with engine.connect() as connection:
        assert connection.scalar(text("SELECT count(*) FROM usuarios")) == 10
